import os
import glob
import pandas as pd
import json
import re
import sys
import colorsys

# Get parent folder from command line arguments
if len(sys.argv) < 2:
    print("Usage: python visualizer.py <parent_folder_path>")
    print("Example: python visualizer.py /path/to/parent/folder")
    sys.exit(1)

parent_folder = sys.argv[1]

# Check if the folder exists
if not os.path.isdir(parent_folder):
    print(f"Error: The folder '{parent_folder}' does not exist.")
    sys.exit(1)

# Find all STEP folders inside the parent folder
step_folders = glob.glob(os.path.join(parent_folder, 'STEP*'))
step_folders.sort(key=lambda x: int(re.search(r'[0-9]+', os.path.basename(x)).group()) if re.search(r'[0-9]+', os.path.basename(x)) else 0)

if not step_folders:
    print("No STEP folders found. Please ensure the script is in the same directory as the STEP folders.")
    sys.exit()

# --- Pre-calculate Global Min/Max Energy ---
global_min_e = float('inf')
global_max_e = float('-inf')

for step_dir in step_folders:
    try:
        status_df_tmp = pd.read_csv(os.path.join(step_dir, 'node_status.csv'))
        energy_df_tmp = pd.read_csv(os.path.join(step_dir, 'nodes_energy.csv'))
        
        status_dict_tmp = {i: row['solution_value'] for i, row in status_df_tmp.iterrows()}
        energy_dict_tmp = energy_df_tmp.set_index('node')[['overall']].to_dict('index')
        
        for n_id, is_active in status_dict_tmp.items():
            if is_active > 0.5 and n_id in energy_dict_tmp:
                val = energy_dict_tmp[n_id]['overall']
                if val < global_min_e: global_min_e = val
                if val > global_max_e: global_max_e = val
    except Exception:
        pass

if global_min_e == float('inf'):
    global_min_e = 0
    global_max_e = 1
elif global_min_e == global_max_e:
    global_max_e = global_min_e + 1

all_steps_data = {}

print(f"Found {len(step_folders)} step folders. Processing...")

for step_dir in step_folders:
    try:
        arch_df = pd.read_csv(os.path.join(step_dir, 'architecture.csv'))
        mapping_df = pd.read_csv(os.path.join(step_dir, 'edge_mapping_output.csv'))
        status_df = pd.read_csv(os.path.join(step_dir, 'node_status.csv'))
        task_mapping_df = pd.read_csv(os.path.join(step_dir, 'mapping.csv'))
        energy_df = pd.read_csv(os.path.join(step_dir, 'nodes_energy.csv'))
        opt_time_df = pd.read_csv(os.path.join(step_dir, 'opt_time.csv'))
        overall_energy_df = pd.read_csv(os.path.join(step_dir, 'overall_energy.csv'))
        edges_df = pd.read_csv(os.path.join(step_dir, 'edges.csv'))
        
        # UPDATED: Reading from cores.csv instead of dvfs.csv
        cores_df = pd.read_csv(os.path.join(step_dir, 'cores.csv'))
        
        try:
            task_info_df = pd.read_csv(os.path.join(step_dir, 'task_mapping_output.csv'))
        except Exception:
            task_info_df = pd.DataFrame()
    except Exception as e:
        print(f"Skipping {step_dir} due to missing files or error: {e}")
        continue

    # Extract dynamic column name for frequencies in case of typos in the CSV
    freq_col = [c for c in cores_df.columns if 'quenc' in c][0]
    dvfs_dict = cores_df.set_index('node')[freq_col].to_dict()
    cores_dict = cores_df.set_index('node')['cores'].to_dict() if 'cores' in cores_df.columns else {}

    opt_stats = opt_time_df.iloc[0].to_dict() if not opt_time_df.empty else {}
    overall_energy_stats = overall_energy_df.iloc[0].to_dict() if not overall_energy_df.empty else {}

    summary_data = {
        'status': opt_stats.get('status', 'N/A'),
        'time': opt_stats.get('time', 0),
        'deadline': opt_stats.get('deadline', 0),
        'objective_value': opt_stats.get('objective_value', 0),
        'overall': overall_energy_stats.get('overall', 0),
        'power': overall_energy_stats.get('power', 0),
        'computation': overall_energy_stats.get('computation', 0),
        'communication': overall_energy_stats.get('communication', 0),
        'base_power': overall_energy_stats.get('base_power', 0)
    }

    mapped_tasks = task_mapping_df[task_mapping_df['solution_value'] == 1.0].copy()
    
    if not task_info_df.empty:
        cols_to_use = task_info_df.columns.difference(mapped_tasks.columns).tolist() + ['task']
        mapped_tasks = mapped_tasks.merge(task_info_df[cols_to_use], on='task', how='left')

    if 'task_type' not in mapped_tasks.columns:
        mapped_tasks['task_type'] = 'UNKNOWN'
    if 'task_name' not in mapped_tasks.columns:
        mapped_tasks['task_name'] = 'UNKNOWN'
    if 'execution_time' not in mapped_tasks.columns:
        mapped_tasks['execution_time'] = 0.0

    node_tasks_dict = (
        mapped_tasks.groupby('node')
        .apply(lambda x: x[['task', 'group', 'frequency', 'task_type', 'task_name', 'execution_time']].to_dict('records'), include_groups=False)
        .to_dict()
    )

    failed_node_indicator = None
    step_name = os.path.basename(step_dir)
    match = re.search(r'(?i)step_?([0-9]+)', step_name)
    if match:
        step_num = int(match.group(1))
        if step_num > 0:
            failed_node_indicator = str(step_num)

    energy_dict = energy_df.set_index('node')[['computation', 'base_power', 'communication', 'overall', 'power']].to_dict('index')
    status_dict = {i: row['solution_value'] for i, row in status_df.iterrows()}

    layer_levels = {'CLOUD': 0, 'EDGE': 1, 'DEVICE': 2}
    layer_colors_active = {'CLOUD': '#b2ebf2', 'EDGE': '#fff59d', 'DEVICE': '#c8e6c9'}
    layer_borders_active = {'CLOUD': '#00acc1', 'EDGE': '#fbc02d', 'DEVICE': '#43a047'}

    unique_nodes = {}
    for _, row in arch_df.iterrows():
        unique_nodes[int(row['node_src'])] = row['node_src_layer']
        unique_nodes[int(row['node_dest'])] = row['node_dest_layer']
        
    layer_nodes = {'CLOUD': [], 'EDGE': [], 'DEVICE': []}
    for node_id, layer in unique_nodes.items():
        layer_nodes[layer].append(node_id)
        
    for layer in layer_nodes:
        layer_nodes[layer].sort()

    node_coords = {}
    layer_y_coords = {'CLOUD': 0, 'EDGE': 250, 'DEVICE': 500}
    horizontal_spacing = 220
    
    for layer, nodes in layer_nodes.items():
        num_nodes = len(nodes)
        start_x = -((num_nodes - 1) * horizontal_spacing) / 2
        for i, node_id in enumerate(nodes):
            node_coords[node_id] = {
                'x': start_x + (i * horizontal_spacing),
                'y': layer_y_coords[layer]
            }

    arch_nodes_dict = {}
    for node_id, layer in unique_nodes.items():
        is_active = status_dict.get(node_id, 0.0) > 0.5
        tasks = node_tasks_dict.get(node_id, [])
        task_count = len(tasks)
        energy_data = energy_dict.get(node_id, {'computation': 0, 'base_power': 0, 'communication': 0, 'overall': 0, 'power': 0})
        max_freq = dvfs_dict.get(node_id, 1) 
        total_cores = cores_dict.get(node_id, 1)
        
        energy_val = energy_data.get('overall', 0)
        
        clean_node_id = str(node_id).strip()
        if clean_node_id.endswith('.0'):
            clean_node_id = clean_node_id[:-2]
            
        if failed_node_indicator and clean_node_id == failed_node_indicator:
            status_text = "Failed"
            status_icon = "🔴"
        elif task_count == 0:
            status_text = "Off"
            status_icon = "⚪"
        else:
            status_text = "Working"
            status_icon = "🟢"
            
        if is_active:
            ratio = max(0.0, min(1.0, (energy_val - global_min_e) / (global_max_e - global_min_e))) if global_max_e > global_min_e else 0.5
            
        todo_icon = "📋" 
        
        label = f"<b>Node {node_id}</b> <i>[{layer}]</i>\n\n" \
                f"───────\n\n" \
                f"{status_icon} <b>{status_text.upper()}</b>\n\n" \
                f"{todo_icon} {task_count}     ⚡ {energy_val:.1f}"
        
        if is_active:
            h = 0.555 - (ratio * 0.555)
            s = 0.85
            l_bg = 0.90
            l_border = 0.40
            
            r_bg, g_bg, b_bg = [int(x * 255) for x in colorsys.hls_to_rgb(h, l_bg, s)]
            r_bd, g_bd, b_bd = [int(x * 255) for x in colorsys.hls_to_rgb(h, l_border, s)]
            
            bg_color = f'rgb({r_bg}, {g_bg}, {b_bg})'
            border_color = f'rgb({r_bd}, {g_bd}, {b_bd})'
            font_color = '#1e293b' 
            border_width, dashes = 2, False
        else:
            bg_color, border_color, font_color = '#fdfdfd', '#cbd5e1', '#94a3b8'
            border_width, dashes = 1, [5, 5]
        
        arch_nodes_dict[node_id] = {
            'id': node_id, 'label': label, 'level': layer_levels[layer], 'shape': 'box', 
            'color': {'background': bg_color, 'border': border_color}, 
            'font': {'multi': 'html', 'color': font_color, 'face': 'Inter', 'size': 18},
            'borderWidth': border_width, 'shapeProperties': {'borderDashes': dashes, 'borderRadius': 8},
            'margin': {'top': 20, 'right': 15, 'bottom': 20, 'left': 15},
            'tasks': tasks, 'energy': energy_data, 'max_freq': max_freq, 'cores': total_cores,
            'x': node_coords[node_id]['x'], 'y': node_coords[node_id]['y'] 
        }
    arch_nodes_list = list(arch_nodes_dict.values())

    edge_weights = {(int(row['src']), int(row['dest'])): float(row['weight']) for _, row in edges_df.iterrows()}
    
    active_edges_info = {}
    for _, row in mapping_df.iterrows():
        src_node, target_node = int(row['src_node']), int(row['target_node'])
        if src_node != target_node:
            pair = (src_node, target_node)
            src_task, target_task = int(row['src_task']), int(row['target_task'])
            weight = edge_weights.get((src_task, target_task), 0.0)
            
            task_info = {
                'src_task': src_task,
                'target_task': target_task,
                'weight': weight
            }
            if pair not in active_edges_info:
                active_edges_info[pair] = []
            active_edges_info[pair].append(task_info)

    arch_edges_list = []
    added_edges = set()
    for _, row in arch_df.iterrows():
        src, dest = int(row['node_src']), int(row['node_dest'])
        pair = (src, dest)
        if pair in added_edges: continue
        added_edges.add(pair)
        
        edge_id = f"arch_edge_{src}_{dest}"
        if pair in active_edges_info:
            info_list = active_edges_info[pair]
            count = len(info_list)
            arch_edges_list.append({
                'id': edge_id, 'from': src, 'to': dest, 'arrows': 'to', 
                'color': {'color': '#ff5722', 'highlight': '#dd2c00'},
                'width': min(1 + (count * 0.8), 10), 
                'communications': info_list
            })
            del active_edges_info[pair]
        else:
            arch_edges_list.append({
                'id': edge_id, 'from': src, 'to': dest, 'arrows': 'to', 
                'color': {'color': '#cccccc', 'highlight': '#aaaaaa'},
                'width': 1, 'dashes': True
            })

    for pair, info_list in active_edges_info.items():
        count = len(info_list)
        edge_id = f"arch_edge_{pair[0]}_{pair[1]}"
        arch_edges_list.append({
            'id': edge_id, 'from': pair[0], 'to': pair[1], 'arrows': 'to', 
            'color': {'color': '#ff5722', 'highlight': '#dd2c00'}, 
            'width': min(1 + (count * 0.8), 10),
            'communications': info_list
        })

    unique_tasks = set(edges_df['src']).union(set(edges_df['dest']))
    task_nodes_list = [{'id': int(t), 'label': str(t), 'shape': 'circle', 'color': {'background': '#e3f2fd', 'border': '#90caf9'}} for t in unique_tasks]
    
    task_edges_list = [{
        'id': f"task_edge_{int(row['src'])}_{int(row['dest'])}",
        'from': int(row['src']), 'to': int(row['dest']), 'arrows': 'to', 
        'color': {'color': '#90caf9'}, 'width': max(1, min(row['weight'] * 0.1, 5))
    } for _, row in edges_df.iterrows()]

    step_name = os.path.basename(step_dir)
    all_steps_data[step_name] = {
        'arch_nodes': arch_nodes_list,
        'arch_edges': arch_edges_list,
        'task_nodes': task_nodes_list,
        'task_edges': task_edges_list,
        'summary': summary_data
    }

all_steps_json = json.dumps(all_steps_data)

# =====================================================================
# --- Write Separated Files (Clean Code Implementation) ---
# =====================================================================

# 1. Write data.js
data_js_content = f"const stepsData = {all_steps_json};\n"
with open(os.path.join(parent_folder, 'data.js'), 'w', encoding='utf-8') as f:
    f.write(data_js_content)

# 2. Write style.css
css_content = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

* { box-sizing: border-box; }
body { font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background-color: #f8fafc; margin: 0; padding: 25px; color: #334155; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #94a3b8; }

h2 { text-align: center; color: #0f172a; margin-bottom: 5px; font-weight: 700; letter-spacing: -0.5px; font-size: 28px; }
p.subtitle { text-align: center; color: #64748b; margin-top: 0; margin-bottom: 25px; font-size: 15px; font-weight: 400; }

/* --- NEW DASHBOARD HEADER CSS --- */
.dashboard-header { display: flex; gap: 20px; margin-bottom: 25px; align-items: stretch; width: 100%; }
.dashboard-card { background: #ffffff; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03); border: 1px solid #e2e8f0; display: flex; overflow: hidden; }

.summary-card { flex-direction: column; width: 280px; flex-shrink: 0; padding: 16px 20px; }
.controls-card { flex: 1; flex-direction: column; justify-content: center; padding: 16px 0; } 
.legends-card { flex-direction: row; flex-shrink: 0; }

.control-section { width: 100%; padding: 0 20px; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.control-section:first-child { border-bottom: 1px dashed #e2e8f0; padding-bottom: 16px; margin-bottom: 16px; }

.legend-section { padding: 16px 20px; display: flex; flex-direction: column; justify-content: flex-start; }
.legend-section:first-child { border-right: 1px solid #e2e8f0; }

.section-heading { font-size: 11px; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 12px 0; width: 100%; text-align: left; }
.control-section .section-heading { text-align: center; }

/* --- SYSTEM MANAGER NODE INJECTION PANEL --- */
#edge-node-controls { display: flex; flex-direction: row; flex-wrap: wrap; justify-content: center; gap: 12px; width: 100%; }

.node-control-item { display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 12px; border-radius: 10px; border: 1px solid #e2e8f0; background: linear-gradient(to bottom, #ffffff, #f8fafc); box-shadow: 0 2px 4px rgba(0,0,0,0.02); transition: all 0.3s ease; position: relative; overflow: hidden; min-width: 140px; }
.node-control-item:hover { transform: translateY(-2px); box-shadow: 0 6px 12px -2px rgba(0,0,0,0.05); border-color: #cbd5e1; }
.node-control-item.failed-state { background: linear-gradient(to bottom, #fff1f2, #ffe4e6); border-color: #fda4af; box-shadow: 0 4px 12px rgba(225, 29, 72, 0.1); }

.node-info-wrapper { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; width: 100%; justify-content: center; }
.node-id-badge { color: #334155; font-family: 'Inter', sans-serif; font-weight: 700; font-size: 14px; letter-spacing: 0.5px; }
.node-control-item.failed-state .node-id-badge { color: #be123c; }

.status-indicator { display: flex; align-items: center; justify-content: center; padding: 4px 8px; border-radius: 12px; background: #d1fae5; color: #047857; font-size: 10px; font-weight: 700; gap: 4px; text-transform: uppercase; }
.node-control-item.failed-state .status-indicator { background: #ffe4e6; color: #be123c; }

.status-dot { width: 6px; height: 6px; border-radius: 50%; background: #10b981; box-shadow: 0 0 4px #10b981; }
.node-control-item.failed-state .status-dot { background: #e11d48; box-shadow: 0 0 6px #e11d48; animation: pulse 1.5s infinite; }

.sys-btn { width: 100%; padding: 8px; font-size: 11px; font-weight: 700; border-radius: 8px; cursor: pointer; text-transform: uppercase; border: 1px solid transparent; transition: all 0.2s; letter-spacing: 0.5px; }
.trigger-fail-btn { background: #ffffff; color: #64748b; border-color: #e2e8f0; box-shadow: 0 1px 2px rgba(0,0,0,0.05); }
.trigger-fail-btn:hover { background: #fef2f2; color: #e11d48; border-color: #fecdd3; }
.node-control-item.failed-state .trigger-fail-btn { background: #e11d48; color: #ffffff; border-color: #e11d48; opacity: 0.8; pointer-events: none; box-shadow: inset 0 2px 4px rgba(0,0,0,0.1); }

.restore-all-wrapper { width: 100%; display: flex; justify-content: center; margin-top: 20px; }
.restore-all-btn { display: flex; align-items: center; justify-content: center; gap: 8px; padding: 10px 24px; font-size: 13px; font-weight: 700; background: linear-gradient(135deg, #10b981, #059669); color: white; border: none; border-radius: 24px; cursor: pointer; transition: all 0.3s ease; box-shadow: 0 4px 6px -1px rgba(16, 185, 129, 0.3), 0 2px 4px -1px rgba(16, 185, 129, 0.2); text-transform: uppercase; letter-spacing: 0.5px; }
.restore-all-btn:hover { transform: translateY(-1px); box-shadow: 0 6px 8px -1px rgba(16, 185, 129, 0.4), 0 4px 6px -1px rgba(16, 185, 129, 0.3); background: linear-gradient(135deg, #059669, #047857); }
.restore-all-btn:active { transform: translateY(1px); box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3); }

@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(225, 29, 72, 0.7); }
    70% { box-shadow: 0 0 0 6px rgba(225, 29, 72, 0); }
    100% { box-shadow: 0 0 0 0 rgba(225, 29, 72, 0); }
}

/* Original popup style step-btn for list/crown toggles */
.step-btn { padding: 6px 12px; font-size: 13px; cursor: pointer; border-radius: 20px; border: 1px solid transparent; transition: all 0.2s ease; font-weight: 600; }

#view-toggles { display: flex; justify-content: center; gap: 20px; margin: 0; align-items: center; }
.toggle-control { display: flex; align-items: center; gap: 8px; font-size: 14px; color: #475569; font-weight: 600; cursor: pointer; user-select: none; }
.toggle-control input { display: none; }
.slider { width: 40px; height: 22px; background-color: #cbd5e1; border-radius: 22px; position: relative; transition: 0.3s; flex-shrink: 0; }
.slider::before { content: ''; position: absolute; width: 16px; height: 16px; border-radius: 50%; left: 3px; bottom: 3px; background-color: white; transition: 0.3s; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
.toggle-control input:checked + .slider { background-color: #3b82f6; }
.toggle-control input:checked + .slider::before { transform: translateX(18px); }

.legend-item { display: flex; align-items: center; font-size: 13px; color: #334155; font-weight: 500; margin-bottom: 8px; }
.legend-item:last-child { margin-bottom: 0; }
.color-box { width: 14px; height: 14px; border-radius: 4px; margin-right: 10px; }
.line-box { width: 20px; height: 2px; margin-right: 10px; }
.dashed-box { width: 14px; height: 14px; border-radius: 4px; margin-right: 10px; border: 2px dashed #94a3b8; background-color: #f8fafc; }

/* --- MAIN CONTAINERS --- */
#main-container { display: flex; gap: 20px; width: 100%; height: calc(100vh - 240px); min-height: 650px; }
.card-wrapper { position: relative; background: #ffffff; border-radius: 16px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03); border: 1px solid #e2e8f0; display: flex; flex-direction: column; gap: 12px; transition: width 0.3s ease; }
#arch-container-wrapper { width: 60%; height: 100%; }
#task-container-wrapper { width: 40%; height: 100%; }

#network-graph, #task-graph { width: 100%; flex: 1; border-radius: 10px; background-color: #f1f5f9; border: 1px solid #e2e8f0; overflow: hidden; }
h3.section-title { margin: 0; color: #0f172a; font-size: 18px; font-weight: 600; letter-spacing: -0.3px; }

#summary-panel { width: 260px; background: rgba(255, 255, 255, 0.95); border: 1px solid #e2e8f0; border-radius: 12px; padding: 16px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); display: flex; flex-direction: column; gap: 5px; }
#summary-panel h3 { margin-top: 0; margin-bottom: 5px; color: #0f172a; border-bottom: 2px solid #3b82f6; padding-bottom: 8px; font-size: 15px; font-weight: 600; line-height: 1.2; }
#summary-panel h4 { margin-top: 5px; margin-bottom: 5px; color: #334155; border-bottom: 1px solid #e2e8f0; padding-bottom: 5px; font-size: 13px; font-weight: 500; }

/* --- POPUP INFO PANEL --- */
#info-panel { display: none; position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 750px; max-width: 90vw; max-height: 85vh; overflow-y: auto; background-color: rgba(255, 255, 255, 0.98); border: 1px solid #e2e8f0; border-radius: 16px; padding: 24px; padding-bottom: 60px; box-shadow: 0 20px 40px -5px rgba(0,0,0,0.15); z-index: 1000; backdrop-filter: blur(12px); pointer-events: auto; }
#info-panel h3 { margin-top: 0; margin-bottom: 15px; color: #0f172a; border-bottom: 2px solid #eab308; padding-bottom: 8px; font-size: 16px; font-weight: 600; }
#info-panel h4 { margin-top: 15px; margin-bottom: 10px; color: #334155; border-bottom: 1px solid #e2e8f0; padding-bottom: 5px; font-size: 14px; font-weight: 500; }

.metric-row { display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 13px; color: #475569; }
.metric-row span:first-child { font-weight: 600; color: #64748b; }

.task-card { border-radius: 8px; padding: 12px; margin-bottom: 10px; font-size: 13px; transition: 0.2s; box-shadow: 0 1px 2px rgba(0,0,0,0.05); }
.task-card strong { font-weight: 600; }

/* CROWN VIEW CSS */
.crown-container { display: flex; flex-direction: column; gap: 8px; margin-top: 10px; width: 100%; overflow-x: auto; padding-bottom: 10px; }
.crown-level { display: flex; justify-content: center; gap: 4px; min-width: max-content; align-items: stretch; }
.crown-group { flex: 1; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; background: rgba(0,0,0,0.03); display: flex; flex-direction: column; align-items: center; justify-content: flex-end; min-width: 40px; }
.crown-group-title { font-size: 11px; color: #475569; font-weight: 800; width: 100%; text-align: center; margin-bottom: 4px; line-height: 1.2; border-bottom: 1px solid #e2e8f0; padding-bottom: 2px; }

.crown-tasks-wrapper { width: 100%; display: flex; flex-direction: column; justify-content: flex-end; gap: 2px; }
.crown-task { display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 3px; font-weight: 600; text-align: center; width: 100%; box-shadow: 0 1px 2px rgba(0,0,0,0.1); border: 1px solid rgba(255,255,255,0.4); position: relative; cursor: pointer; overflow: visible; flex-shrink: 0; box-sizing: border-box; transition: all 0.3s ease;}

/* GLOBAL TOOLTIP CSS */
#global-tooltip { position: fixed; background: #1e293b; color: #f8fafc; padding: 8px 12px; border-radius: 6px; font-size: 12px; font-weight: 500; text-align: left; white-space: nowrap; z-index: 999999; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.2); pointer-events: none; display: none; transform: translate(-50%, -100%); }
#global-tooltip strong { color: #94a3b8; font-weight: 600; }
.crown-task:hover { z-index: 9999; }

.close-btn { float: right; cursor: pointer; color: #94a3b8; font-size: 20px; line-height: 20px; pointer-events: auto; padding: 5px; margin: -5px -5px 0 0; }
.close-btn:hover { color: #ef4444; }

.show-arch-only #arch-container-wrapper { width: 100% !important; }
.show-arch-only #task-container-wrapper { display: none !important; }
.show-task-only #arch-container-wrapper { display: none !important; }
.show-task-only #task-container-wrapper { width: 100% !important; }
.show-none { display: none !important; }

@media (max-width: 1300px) {
    .dashboard-header { flex-direction: column; gap: 15px; }
    .summary-card, .controls-card, .legends-card { width: 100%; flex-direction: row; }
    .controls-card { flex-direction: column; padding: 16px 0; }
    #main-container { flex-direction: column; height: auto; min-height: auto; }
    #arch-container-wrapper { width: 100%; height: 650px; }
    #task-container-wrapper { width: 100%; height: 450px; }
    #info-panel { left: 50%; transform: translateX(-50%); width: 90%; right: unset; top: 80px; flex-shrink: 0; }
}
"""
with open(os.path.join(parent_folder, 'style.css'), 'w', encoding='utf-8') as f:
    f.write(css_content.strip())

# 3. Write script.js
js_content = r"""
const stepNames = Object.keys(stepsData);
stepNames.sort((a, b) => {
    let numA = parseInt(a.replace(/[^0-9]/g, '')) || 0;
    let numB = parseInt(b.replace(/[^0-9]/g, '')) || 0;
    return numA - numB;
});

// Global State for UI
window.currentNodeId = null;
window.isExecutionTimeView = false;
window.currentViewMode = 'crown'; 
window.currentStepLoaded = null;

var arch_nodes = new vis.DataSet();
var arch_edges = new vis.DataSet();
var task_nodes = new vis.DataSet();
var task_edges = new vis.DataSet();

var arch_network = new vis.Network(document.getElementById("network-graph"), {nodes: arch_nodes, edges: arch_edges}, {
    layout: { hierarchical: false },
    physics: false, edges: { smooth: { type: 'cubicBezier', forceDirection: 'vertical', roundness: 0.4 } },
    interaction: { hover: true, zoomView: true, dragView: true, dragNodes: true }
});

var task_network = new vis.Network(document.getElementById("task-graph"), {nodes: task_nodes, edges: task_edges}, {
    layout: { hierarchical: { direction: "DU", sortMethod: "directed", levelSeparation: 80, nodeSpacing: 60 } },
    physics: false, edges: { smooth: { type: 'cubicBezier', forceDirection: 'vertical', roundness: 0.4 }, color: { inherit: false } },
    nodes: { font: { color: '#1565c0', face: 'Tahoma' } }, interaction: { hover: true, zoomView: true, dragView: true }
});

// Global Tooltip Handlers
window.showGlobalTooltip = function(e, content) {
    var tooltip = document.getElementById('global-tooltip');
    tooltip.innerHTML = content;
    tooltip.style.display = 'block';
    
    var x = e.clientX;
    var y = e.clientY;
    var tooltipRect = tooltip.getBoundingClientRect();
    
    if (y - tooltipRect.height - 15 < 0) {
        tooltip.style.transform = 'translate(-50%, 0)';
        tooltip.style.top = (y + 15) + 'px';
    } else {
        tooltip.style.transform = 'translate(-50%, -100%)';
        tooltip.style.top = (y - 15) + 'px';
    }
    
    if (x - (tooltipRect.width / 2) < 0) {
        tooltip.style.left = (tooltipRect.width / 2 + 10) + 'px';
    } else if (x + (tooltipRect.width / 2) > window.innerWidth) {
        tooltip.style.left = (window.innerWidth - tooltipRect.width / 2 - 10) + 'px';
    } else {
        tooltip.style.left = x + 'px';
    }
};

window.hideGlobalTooltip = function() {
    var tooltip = document.getElementById('global-tooltip');
    tooltip.style.display = 'none';
};

window.updateViews = function() {
    var mc = document.getElementById('main-container');
    var showArch = document.getElementById('toggle-arch').checked;
    var showTask = document.getElementById('toggle-task').checked;
    var showSummary = document.getElementById('toggle-summary').checked;
    
    document.getElementById('summary-card').style.display = showSummary ? 'flex' : 'none';
    
    mc.className = '';
    if (showArch && !showTask) mc.classList.add('show-arch-only');
    else if (!showArch && showTask) mc.classList.add('show-task-only');
    else if (!showArch && !showTask) mc.classList.add('show-none');
    
    setTimeout(() => {
        if(showArch && arch_network) arch_network.fit({animation: true});
        if(showTask && task_network) task_network.fit({animation: true});
    }, 50);
};

// INITIALIZE SYSTEM MANAGER CONTROL PANEL (EDGE NODES ONLY)
window.initControlPanel = function() {
    let baseStep = stepNames.find(s => {
        let m = s.match(/\d+/);
        return m && parseInt(m[0]) === 0;
    }) || stepNames[0];
    
    let baseData = stepsData[baseStep];
    let edgeNodeIds = [];
    
    if (baseData && baseData.arch_nodes) {
        baseData.arch_nodes.forEach(n => {
            if(n.label.includes('[EDGE]')) {
                edgeNodeIds.push(n.id);
            }
        });
    }
    
    let controlsHtml = '<div id="edge-node-controls">';
    edgeNodeIds.sort((a, b) => a - b).forEach(nodeId => {
        let stepForNode = stepNames.find(s => {
            let m = s.match(/\d+/);
            return m && parseInt(m[0]) === nodeId;
        });
        
        if (stepForNode) {
            controlsHtml += `
                <div class="node-control-item" id="control-item-${nodeId}">
                    <div class="node-info-wrapper">
                        <div class="node-id-badge">EDGE-${nodeId}</div>
                    </div>
                    <div class="status-indicator" id="status-ind-${nodeId}">
                        <div class="status-dot"></div> <span id="status-text-${nodeId}">Healthy</span>
                    </div>
                    <button class="sys-btn trigger-fail-btn" id="btn-fail-${nodeId}" onclick="loadStep('${stepForNode}')" style="margin-top: 12px;">
                        Inject Fault
                    </button>
                </div>
            `;
        }
    });
    controlsHtml += '</div>';
    
    if (edgeNodeIds.length === 0) {
        controlsHtml = '<div style="color: #94a3b8; font-size: 13px; padding: 15px; text-align: center; background: #f8fafc; border-radius: 8px; border: 1px dashed #cbd5e1;">No Edge Node scenarios available.</div>';
    } else {
        let faultFreeStep = stepNames.find(s => {
            let m = s.match(/\d+/);
            return m && parseInt(m[0]) === 0;
        });
        if (faultFreeStep) {
            controlsHtml += `
                <div class="restore-all-wrapper">
                    <button class="restore-all-btn" onclick="loadStep('${faultFreeStep}')">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path><path d="M3 3v5h5"></path></svg>
                        Restore System (Fault-Free)
                    </button>
                </div>
            `;
        }
    }
    
    document.getElementById('step-controls').innerHTML = controlsHtml;
};

window.loadStep = function(stepName) {
    window.currentStepLoaded = stepName;
    
    let numMatch = stepName.match(/\d+/);
    let num = numMatch ? parseInt(numMatch[0]) : 0;
    
    // Reset all to healthy state in the manager
    document.querySelectorAll('.node-control-item').forEach(item => {
        item.classList.remove('failed-state');
        let nodeId = item.id.replace('control-item-', '');
        let btn = document.getElementById('btn-fail-' + nodeId);
        let txt = document.getElementById('status-text-' + nodeId);
        if(btn) {
            btn.innerText = 'Inject Fault';
            btn.disabled = false;
        }
        if(txt) {
            txt.innerText = 'Healthy';
        }
    });
    
    // Apply failed state styling
    if (num !== 0) {
        let activeItem = document.getElementById('control-item-' + num);
        if (activeItem) {
            activeItem.classList.add('failed-state');
            let btn = document.getElementById('btn-fail-' + num);
            let txt = document.getElementById('status-text-' + num);
            if(btn) {
                btn.innerText = 'System Failed';
                btn.disabled = true;
            }
            if(txt) {
                txt.innerText = 'Offline';
            }
        }
    }
    
    let titleContext = num === 0 ? "Fault-Free" : "Node " + num + " Failed";
    document.getElementById('current-step-title').innerText = "Physical Architecture (" + titleContext + ")";
    
    document.getElementById('info-panel').style.display = 'none';
    window.hideGlobalTooltip();
    window.currentNodeId = null;

    var data = stepsData[stepName];
    
    arch_nodes.clear(); arch_nodes.add(data.arch_nodes);
    arch_edges.clear(); arch_edges.add(data.arch_edges);
    task_nodes.clear(); task_nodes.add(data.task_nodes);
    task_edges.clear(); task_edges.add(data.task_edges);

    arch_network.fit({animation: true});
    task_network.fit({animation: true});

    var sum = data.summary;
    var summaryHtml = `
        <div class='metric-row'><span>Status:</span> <span style="color: #27ae60; font-weight:bold; text-transform: uppercase;">${sum.status}</span></div>
        <div class='metric-row'><span>Time:</span> <span>${parseFloat(sum.time).toFixed(2)} s</span></div>
        <div class='metric-row'><span>Deadline:</span> <span>${parseFloat(sum.deadline).toFixed(2)} s</span></div>
        <div class='metric-row'><span>Objective Value:</span> <span>${parseFloat(sum.objective_value).toFixed(2)}</span></div>
        <div style="margin: 8px 0; border-top: 1px solid #e2e8f0;"></div>
        <div class='metric-row'><span>Overall Energy:</span> <span>${parseFloat(sum.overall).toFixed(2)}</span></div>
        <div class='metric-row'><span>Power:</span> <span>${parseFloat(sum.power).toFixed(2)}</span></div>
        <div class='metric-row'><span>Computation:</span> <span>${parseFloat(sum.computation).toFixed(2)}</span></div>
        <div class='metric-row'><span>Communication:</span> <span>${parseFloat(sum.communication).toFixed(2)}</span></div>
        <div class='metric-row'><span>Base Energy:</span> <span>${parseFloat(sum.base_power).toFixed(2)}</span></div>
    `;
    document.getElementById('summary-content').innerHTML = summaryHtml;
};

window.renderNodeDetails = function(nodeId) {
    var panel = document.getElementById('info-panel');
    var content = document.getElementById('info-content');
    var clickedNode = arch_nodes.get(nodeId);
    
    if(!clickedNode) return;

    var tasks = clickedNode.tasks; 
    var energy = clickedNode.energy;
    var maxFreq = clickedNode.max_freq || 1;
    var totalCores = clickedNode.cores || 1;
    
    var activeStepData = stepsData[window.currentStepLoaded];
    var deadline = parseFloat(activeStepData.summary.deadline) || 1.0;
    
    var isProportional = window.isExecutionTimeView === true;
    
    var updateArray = [];
    task_nodes.forEach(function(node) {
        updateArray.push({id: node.id, color: {background: '#e3f2fd', border: '#90caf9'}});
    });
    task_nodes.update(updateArray);

    if (tasks && tasks.length > 0) {
        var highlightArray = [];
        var taskIds = [];
        tasks.forEach(function(t) {
            taskIds.push(t.task);
            if (t.task_type === 'TRANSFER') {
                highlightArray.push({id: t.task, color: {background: '#e040fb', border: '#aa00ff'}}); 
            } else {
                highlightArray.push({id: t.task, color: {background: '#ffeb3b', border: '#f57f17'}}); 
            }
        });
        task_nodes.update(highlightArray);
        task_network.fit({nodes: taskIds, animation: true});
    }

    var html = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; border-bottom: 2px solid #eab308; padding-bottom: 8px;">
            <h3 style="margin: 0; border: none; padding: 0;">Node ${nodeId} Details</h3>
            <div style="display: flex; align-items: center; gap: 20px;">
                <label class="toggle-control" style="font-size: 13px; margin: 0; padding-right: 15px; border-right: 1px solid #cbd5e1;" title="Scale tasks by Execution Time">
                    <input type="checkbox" onchange="window.isExecutionTimeView = this.checked; window.reRenderCurrentNode();" ${isProportional ? "checked" : ""}>
                    <span class="slider"></span>
                    Execution Time
                </label>
                <button id="crown-btn" class="step-btn" style="padding: 6px 10px; font-size: 13px; margin: 0; background: #3b82f6; color: white; border-color: #3b82f6;" onclick="toggleCrownView()">List View</button>
            </div>
        </div>
    `;
    
    if (energy) {
        html += "<h4>Energy Metrics</h4>";
        html += "<div class='metric-row'><span>Overall:</span> <span>" + parseFloat(energy.overall).toFixed(2) + "</span></div>";
        html += "<div class='metric-row'><span>Power:</span> <span>" + parseFloat(energy.power).toFixed(2) + "</span></div>";
        html += "<div class='metric-row'><span>Computation:</span> <span>" + parseFloat(energy.computation).toFixed(2) + "</span></div>";
        html += "<div class='metric-row'><span>Communication:</span> <span>" + parseFloat(energy.communication).toFixed(2) + "</span></div>";
        html += "<div class='metric-row'><span>Base Energy:</span> <span>" + parseFloat(energy.base_power).toFixed(2) + "</span></div>";
    }
    
    html += "<div id='list-view-content' style='display: none;'>";
    html += "<h4>Assigned Tasks (" + (tasks ? tasks.length : 0) + ")</h4>";
    
    if (tasks && tasks.length > 0) {
        tasks.sort((a, b) => a.group - b.group);
        for (var i = 0; i < tasks.length; i++) {
            let freq = tasks[i].frequency;
            let maxLevel = Math.max(1, maxFreq - 1);
            let ratio = Math.max(0, Math.min(1, freq / maxLevel));
            
            let lightness = 95 - (ratio * 60);
            let bgColor = "hsl(0, 100%, " + lightness + "%)";
            let textColor = lightness < 60 ? 'white' : '#2c3e50';

            let taskName = (tasks[i].task_name && tasks[i].task_name !== 'UNKNOWN') ? " (" + tasks[i].task_name + ")" : "";
            let taskType = tasks[i].task_type || 'UNKNOWN';
            
            let execTime = tasks[i].execution_time || 0;
            let execRatio = Math.max(0, Math.min(100, (execTime / deadline) * 100)).toFixed(1);
            let pBarColor = lightness < 60 ? '#ffffff' : '#3b82f6';

            html += "<div class='task-card' style='background-color: " + bgColor + "; border: 1px solid #ffcdd2;'>" +
                        "<div style='color: " + textColor + "'><strong>Task ID:</strong> " + tasks[i].task + taskName + "</div>" +
                        "<div style='color: " + textColor + "'><strong>Type:</strong> " + taskType + "</div>" +
                        "<div style='color: " + textColor + "'><strong>Core Group:</strong> " + tasks[i].group + "</div>" +
                        "<div style='color: " + textColor + "'><strong>Frequency:</strong> " + tasks[i].frequency + " / " + maxLevel + "</div>" +
                        "<div style='color: " + textColor + "; margin-top: 4px;'><strong>Execution Time:</strong> " + execTime.toFixed(4) + "s (" + execRatio + "% of Deadline)</div>" +
                        "<div style='width: 100%; background-color: rgba(0,0,0,0.1); border-radius: 4px; height: 6px; margin-top: 6px;'><div style='width: " + execRatio + "%; background-color: " + pBarColor + "; height: 100%; border-radius: 4px;'></div></div>" +
                     "</div>";
        }
    } else {
        html += "<p><em>No tasks assigned to this node.</em></p>";
    }
    html += "</div>";
    
    html += "<div id='crown-view-content' style='display: block;'>";
    html += "<h4>Core Group Hierarchy</h4>";
    
    if (tasks && tasks.length > 0 && totalCores > 0) {
        let DEADLINE_PX = 300; 

        html += "<div class='crown-container'>";
        let maxHierarchyLevel = Math.floor(Math.log2(totalCores));
        
        for (let level = 0; level <= maxHierarchyLevel; level++) {
            html += "<div class='crown-level'>";
            
            let startGroup = Math.pow(2, level);
            let endGroup = Math.min(Math.pow(2, level + 1) - 1, (totalCores * 2) - 1);
            
            for (let g = startGroup; g <= endGroup; g++) {
                html += "<div style='flex: 1; min-width: 38px; display: flex; flex-direction: column; align-items: stretch; gap: 4px;'>";
                
                let groupStyle = isProportional ? ("height: " + DEADLINE_PX + "px;") : "flex: 1; min-height: 40px;";
                
                html += "<div class='crown-group' style='" + groupStyle + "'>";
                html += "<div class='crown-group-title' " + (isProportional ? "style='margin-bottom: auto;'" : "") + ">G" + g + "</div>";
                
                html += "<div class='crown-tasks-wrapper' style='width: 100%; display: flex; flex-direction: column; justify-content: flex-end; gap: " + (isProportional ? "0px" : "4px") + "; " + (!isProportional ? "flex: 1;" : "") + "'>";
                
                let gTasks = tasks.filter(t => t.group == g && t.execution_time > 0);
                
                gTasks.forEach(t => {
                    let maxLevel = Math.max(1, maxFreq - 1);
                    let ratio = Math.max(0, Math.min(1, t.frequency / maxLevel));
                    let lightness = 95 - (ratio * 60);
                    let bgColor = "hsl(0, 100%, " + lightness + "%)";
                    let textColor = lightness < 60 ? 'white' : '#2c3e50';
                    
                    let execTime = t.execution_time || 0;
                    let execRatio = Math.max(0, Math.min(100, (execTime / deadline) * 100)).toFixed(1);
                    
                    let taskStyle = "";
                    let innerLabel = "";
                    
                    if (isProportional) {
                        let taskHeightPx = (execTime / deadline) * DEADLINE_PX;
                        taskHeightPx = Math.max(16, taskHeightPx); 
                        taskStyle = "height: " + taskHeightPx + "px;";
                        innerLabel = "<span style='font-size: 8px; opacity: 0.9; margin-top: 1px;'>" + execRatio + "%</span>";
                    } else {
                        taskStyle = "flex: 1; min-height: 35px; padding: 4px;";
                    }
                    
                    let hoverText = "<strong>Task:</strong> " + t.task + "<br><strong>Name:</strong> " + (t.task_name || 'UNKNOWN') + "<br><strong>Type:</strong> " + (t.task_type || 'UNKNOWN') + "<br><strong>Group:</strong> " + t.group + "<br><strong>Freq:</strong> " + t.frequency + "<br><strong>Exec:</strong> " + execTime.toFixed(4) + "s (" + execRatio + "%)";
                    let safeHoverText = hoverText.replace(/'/g, "&apos;").replace(/"/g, "&quot;");
                    
                    html += "<div class='crown-task' style='background-color: " + bgColor + "; color: " + textColor + "; " + taskStyle + "' onmousemove='window.showGlobalTooltip(event, \"" + safeHoverText + "\")' onmouseleave='window.hideGlobalTooltip()'>";
                    html += "<span style='font-size: 13px; font-weight: 700; line-height: 1.1;'>T" + t.task + "</span>";
                    html += innerLabel;
                    html += "</div>";
                });
                
                html += "</div></div>"; 

                if (level === maxHierarchyLevel) {
                    html += "<div style='display: flex; justify-content: center; margin-top: 2px;' title='CPU Core'><svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='4' y='4' width='16' height='16' rx='2' ry='2'></rect><rect x='9' y='9' width='6' height='6'></rect><line x1='9' y1='1' x2='9' y2='4'></line><line x1='15' y1='1' x2='15' y2='4'></line><line x1='9' y1='20' x2='9' y2='23'></line><line x1='15' y1='20' x2='15' y2='23'></line><line x1='20' y1='9' x2='23' y2='9'></line><line x1='20' y1='14' x2='23' y2='14'></line><line x1='1' y1='9' x2='4' y2='9'></line><line x1='1' y1='14' x2='4' y2='14'></line></svg></div>";
                }
                html += "</div>"; 
            }
            html += "</div>"; 
        }
        html += "</div>"; 
    } else {
        html += "<p><em>Insufficient data to render Crown View.</em></p>";
    }
    html += "</div>"; 

    content.innerHTML = html;
    panel.style.display = 'block';

    if (window.currentViewMode === 'list') {
        document.getElementById('list-view-content').style.display = 'block';
        document.getElementById('crown-view-content').style.display = 'none';
        document.getElementById('crown-btn').innerHTML = 'Crown View';
        document.getElementById('crown-btn').style.background = '#eab308';
        document.getElementById('crown-btn').style.borderColor = '#eab308';
    } else {
        document.getElementById('list-view-content').style.display = 'none';
        document.getElementById('crown-view-content').style.display = 'block';
        document.getElementById('crown-btn').innerHTML = 'List View';
        document.getElementById('crown-btn').style.background = '#3b82f6';
        document.getElementById('crown-btn').style.borderColor = '#3b82f6';
    }
};

window.reRenderCurrentNode = function() {
    if (window.currentNodeId !== null) {
        renderNodeDetails(window.currentNodeId);
    }
};

arch_network.on("click", function (params) {
    var panel = document.getElementById('info-panel');
    window.hideGlobalTooltip();
    
    if (params.nodes.length > 0) {
        window.currentNodeId = params.nodes[0];
        renderNodeDetails(window.currentNodeId);
        
    } else if (params.edges.length > 0) {
        window.currentNodeId = null;
        var edgeId = params.edges[0];
        var clickedEdge = arch_edges.get(edgeId);
        
        if (clickedEdge && clickedEdge.communications) {
            var comms = clickedEdge.communications;
            var numTasks = comms.length;
            var sumWeights = 0;
            
            var html = "<h3>Link " + clickedEdge.from + " &rarr; " + clickedEdge.to + "</h3>";
            html += "<h4>Summary</h4>";
            html += "<div class='metric-row'><span>Total Comm Tasks:</span> <span>" + numTasks + "</span></div>";
            
            comms.forEach(c => sumWeights += c.weight);
            html += "<div class='metric-row'><span>Total Weight:</span> <span>" + sumWeights.toFixed(4) + "</span></div>";
            
            html += "<h4>Communication Details</h4>";
            comms.forEach(c => {
                html += "<div class='task-card' style='background-color: #fdfdfd; border: 1px solid #dcdde1; margin-bottom: 5px; padding: 8px;'>";
                html += "<div style='color: #2c3e50;'><strong>Task " + c.src_task + " &rarr; Task " + c.target_task + "</strong></div>";
                html += "<div style='color: #e84118; margin-top: 5px;'><strong>Weight: " + c.weight.toFixed(4) + "</strong></div>";
                html += "</div>";
            });
            
            document.getElementById('info-content').innerHTML = html;
            panel.style.display = 'block';
            
            var updateArray = [];
            task_nodes.forEach(function(node) {
                updateArray.push({id: node.id, color: {background: '#e3f2fd', border: '#90caf9'}});
            });
            task_nodes.update(updateArray);

            var resetEdges = [];
            task_edges.forEach(function(edge) {
                resetEdges.push({id: edge.id, color: {color: '#90caf9'}});
            });
            task_edges.update(resetEdges);
            
            var highlightEdges = [];
            var taskIds = [];
            comms.forEach(c => {
                if (c.src_task !== undefined && c.target_task !== undefined) {
                    var tEdgeId = "task_edge_" + c.src_task + "_" + c.target_task;
                    highlightEdges.push({id: tEdgeId, color: {color: '#ff5722'}}); 
                    taskIds.push(c.src_task);
                    taskIds.push(c.target_task);
                }
            });
            task_edges.update(highlightEdges);
            task_network.fit({nodes: taskIds, animation: true});
            
        } else {
            panel.style.display = 'none';
            var updateArray = [];
            task_nodes.forEach(function(node) {
                updateArray.push({id: node.id, color: {background: '#e3f2fd', border: '#90caf9'}});
            });
            task_nodes.update(updateArray);
            
            var resetEdges = [];
            task_edges.forEach(function(edge) {
                resetEdges.push({id: edge.id, color: {color: '#90caf9'}});
            });
            task_edges.update(resetEdges);
            task_network.fit({animation: true});
        }
    } else {
        window.currentNodeId = null;
        panel.style.display = 'none';
        var updateArray = [];
        task_nodes.forEach(function(node) {
            updateArray.push({id: node.id, color: {background: '#e3f2fd', border: '#90caf9'}});
        });
        task_nodes.update(updateArray);

        var resetEdges = [];
        task_edges.forEach(function(edge) {
            resetEdges.push({id: edge.id, color: {color: '#90caf9'}});
        });
        task_edges.update(resetEdges);
        task_network.fit({animation: true});
    }
});

// START
if(stepNames.length > 0) {
    window.initControlPanel();
    let faultFreeStep = stepNames.find(s => {
        let m = s.match(/\d+/);
        return m && parseInt(m[0]) === 0;
    });
    loadStep(faultFreeStep || stepNames[0]);
} else {
    document.getElementById('step-controls').innerHTML = "<p style='color:red;'>No Step data found!</p>";
}

window.toggleCrownView = function() {
    var lv = document.getElementById('list-view-content');
    var cv = document.getElementById('crown-view-content');
    var btn = document.getElementById('crown-btn');
    if (!lv || !cv || !btn) return;
    
    window.hideGlobalTooltip();
    
    if (lv.style.display === 'none') {
        lv.style.display = 'block';
        cv.style.display = 'none';
        btn.innerHTML = 'Crown View';
        btn.style.background = '#eab308';
        btn.style.borderColor = '#eab308';
        window.currentViewMode = 'list';
    } else {
        lv.style.display = 'none';
        cv.style.display = 'block';
        btn.innerHTML = 'List View';
        btn.style.background = '#3b82f6';
        btn.style.borderColor = '#3b82f6';
        window.currentViewMode = 'crown';
    }
};
"""
with open(os.path.join(parent_folder, 'script.js'), 'w', encoding='utf-8') as f:
    f.write(js_content.strip())

# 4. Write index.html
html_content = r"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Multi-Step Task Mapping Dashboard</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div id="global-tooltip"></div>

    <h2>Multi-Step Task Mapping Dashboard</h2>
    <p class="subtitle">Select a scenario below. Click Nodes to see Task details sorted by Core Group with Frequency Red-Shading.</p>
    
    <div class="dashboard-header">
        <div id="summary-card" class="dashboard-card summary-card">
            <div class="section-heading">Optimization Summary</div>
            <div id="summary-content" style="display: flex; flex-direction: column; gap: 4px;"></div>
        </div>
        
        <div class="dashboard-card controls-card">
            <div class="control-section">
                <div class="section-heading">Node Failure Injection</div>
                <div id="step-controls"></div>
            </div>
            <div class="control-section">
                <div class="section-heading">View Options</div>
                <div id="view-toggles">
                    <label class="toggle-control">
                        <input type="checkbox" id="toggle-arch" checked onchange="updateViews()">
                        <span class="slider"></span>
                        Physical Arch
                    </label>
                    <label class="toggle-control">
                        <input type="checkbox" id="toggle-task" checked onchange="updateViews()">
                        <span class="slider"></span>
                        Task Graph
                    </label>
                    <label class="toggle-control">
                        <input type="checkbox" id="toggle-summary" checked onchange="updateViews()">
                        <span class="slider"></span>
                        Summary Info
                    </label>
                </div>
            </div>
        </div>

        <div class="dashboard-card legends-card">
            <div class="legend-section">
                <div class="section-heading">Physical Architecture</div>
                <div class="legend-item">
                    <div style="background: linear-gradient(to right, hsl(200, 85%, 90%), hsl(150, 85%, 90%), hsl(100, 85%, 90%), hsl(50, 85%, 90%), hsl(0, 85%, 90%)); border: 1px solid #666; width: 60px; height: 16px; border-radius: 3px; margin-right: 8px; flex-shrink: 0;"></div>
                    <span>Active Node Energy</span>
                </div>
                <div class="legend-item"><div class="dashed-box"></div> Inactive Node</div>
                <div class="legend-item"><div class="line-box" style="border-top: 4px solid #ff5722;"></div> Active Link</div>
                <div class="legend-item"><div class="line-box" style="border-top: 2px dashed #cccccc;"></div> Passive Link</div>
            </div>
            <div class="legend-section">
                <div class="section-heading">Task Graph</div>
                <div class="legend-item"><div class="color-box" style="background-color: #ffeb3b; border: 2px solid #f57f17;"></div> Mapped Task</div>
                <div class="legend-item"><div class="color-box" style="background-color: #e040fb; border: 2px solid #aa00ff;"></div> TRANSFER Task</div>
            </div>
        </div>
    </div>

    <div id="main-container">
        <div id="arch-container-wrapper" class="card-wrapper">
            <h3 class="section-title" id="current-step-title">Physical Architecture</h3>
            <div id="network-graph"></div>

            <div id="info-panel">
                <span class="close-btn" onclick="document.getElementById('info-panel').style.display='none';">&times;</span>
                <div id="info-content"></div>
            </div>
        </div>

        <div id="task-container-wrapper" class="card-wrapper">
            <h3 class="section-title">Task Graph (DAG)</h3>
            <div id="task-graph"></div>
        </div>
    </div>

    <script type="text/javascript" src="data.js"></script>
    <script type="text/javascript" src="script.js"></script>
</body>
</html>
"""
with open(os.path.join(parent_folder, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html_content.strip())
    
print("Successfully generated isolated index.html, style.css, script.js, and data.js!")