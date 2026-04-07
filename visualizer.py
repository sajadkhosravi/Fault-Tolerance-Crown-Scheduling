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

# Find all valid scenario folders (must contain architecture.csv and nodes.csv)
scenario_folders = []
for item in os.listdir(parent_folder):
    item_path = os.path.join(parent_folder, item)
    if os.path.isdir(item_path):
        if os.path.exists(os.path.join(item_path, 'architecture.csv')) and os.path.exists(os.path.join(item_path, 'nodes.csv')):
            scenario_folders.append(item_path)

# Safely sort folders logically (numbers first, then alphabetical fallback)
def sort_key(folder_path):
    basename = os.path.basename(folder_path)
    match = re.search(r'\d+', basename)
    if match:
        return (0, int(match.group()), basename)
    else:
        return (1, 0, basename)

scenario_folders.sort(key=sort_key)

if not scenario_folders:
    print("No valid scenario folders found. Please ensure the script points to a directory containing your scenario subfolders.")
    sys.exit()

# --- Pre-calculate Global Min/Max Energy (from nodes_energy.csv) ---
global_min_e = float('inf')
global_max_e = float('-inf')

for step_dir in scenario_folders:
    try:
        energy_df_tmp = pd.read_csv(os.path.join(step_dir, 'nodes_energy.csv'))
        if 'overall' in energy_df_tmp.columns:
            for val in energy_df_tmp['overall']:
                if val > 0:  # Only consider nodes that are actively consuming energy
                    if val < global_min_e: global_min_e = val
                    if val > global_max_e: global_max_e = val
    except Exception:
        pass

if global_min_e == float('inf'):
    global_min_e, global_max_e = 0, 1
elif global_min_e == global_max_e:
    global_max_e = global_min_e + 1

all_steps_data = {}

print(f"Found {len(scenario_folders)} scenario folders. Processing...")

for step_dir in scenario_folders:
    scenario_id = os.path.basename(step_dir)
    
    try:
        arch_df = pd.read_csv(os.path.join(step_dir, 'architecture.csv'))
        edges_df = pd.read_csv(os.path.join(step_dir, 'edges.csv'))
        nodes_df = pd.read_csv(os.path.join(step_dir, 'nodes.csv'))
        opt_time_df = pd.read_csv(os.path.join(step_dir, 'opt_time.csv'))
        overall_energy_df = pd.read_csv(os.path.join(step_dir, 'overall_energy.csv'))
        
        # Load mappings
        task_mapping_df = pd.read_csv(os.path.join(step_dir, 'task_mapping_output.csv'))
        mapping_df = pd.read_csv(os.path.join(step_dir, 'edge_mapping_output.csv'))
        energy_df = pd.read_csv(os.path.join(step_dir, 'nodes_energy.csv'))
        
    except Exception as e:
        print(f"Skipping {scenario_id} due to missing core files or read error: {e}")
        continue

    # Setup Hardware dicts from nodes.csv
    cores_dict = nodes_df.set_index('node')['cores'].to_dict() if 'cores' in nodes_df.columns else {}
    freq_dict = nodes_df.set_index('node')['frequencies'].to_dict() if 'frequencies' in nodes_df.columns else {}
    status_dict = nodes_df.set_index('node')['status'].to_dict() if 'status' in nodes_df.columns else {}

    # Strict Detection of Failed Node directly from nodes.csv
    failed_node_id = None
    if 'status' in nodes_df.columns:
        failed_search = nodes_df[nodes_df['status'].astype(str).str.upper().isin(['FAILED', 'FAIL'])]['node'].tolist()
        if failed_search:
            failed_node_id = int(failed_search[0])

    # --- Extract Global Summary Stats (from overall_energy & opt_time) ---
    opt_stats = opt_time_df.iloc[0].to_dict() if not opt_time_df.empty else {}
    oe_stats = overall_energy_df.iloc[0].to_dict() if not overall_energy_df.empty else {}

    summary_data = {
        'status': opt_stats.get('status', 'N/A'),
        'time': opt_stats.get('time', 0),
        'deadline': opt_stats.get('deadline', 0),
        'objective_value': opt_stats.get('objective_value', 0),
        'method': opt_stats.get('method', 'N/A'),
        'method_type': opt_stats.get('method_type', 'N/A'),
        'preserve_mapping_level': opt_stats.get('preserve_mapping_level', 'N/A'),
        'overall': oe_stats.get('overall', oe_stats.get('Overall', 0)),
        'power': oe_stats.get('power', oe_stats.get('Power', 0)),
        'computation': oe_stats.get('computation', oe_stats.get('Computation', 0)),
        'communication': oe_stats.get('communication', oe_stats.get('Communication', 0)),
        'base_energy': oe_stats.get('base_energy', oe_stats.get('base_power', 0)),
        'failed_node': failed_node_id
    }

    # Node Energy Dictionary
    energy_cols = ['computation', 'base_energy', 'communication', 'overall', 'power']
    actual_energy_cols = [c for c in energy_cols if c in energy_df.columns]
    energy_dict = energy_df.set_index('node')[actual_energy_cols].to_dict('index') if not energy_df.empty else {}

    # --- Process Task Mappings ---
    mapped_tasks = task_mapping_df.copy()
    if 'execution_time' not in mapped_tasks.columns: mapped_tasks['execution_time'] = 0.0
    if 'energy' not in mapped_tasks.columns: mapped_tasks['energy'] = 0.0
    if 'task_type' not in mapped_tasks.columns: mapped_tasks['task_type'] = 'UNKNOWN'
    if 'task_name' not in mapped_tasks.columns: mapped_tasks['task_name'] = 'UNKNOWN'
    
    mapped_tasks['execution_time'] = mapped_tasks['execution_time'].fillna(0.0)
    mapped_tasks['energy'] = mapped_tasks['energy'].fillna(0.0)

    node_tasks_dict = (
        mapped_tasks.groupby('node')
        .apply(lambda x: x[['task', 'group', 'frequency', 'task_type', 'task_name', 'execution_time', 'energy']].to_dict('records'), include_groups=False)
        .to_dict()
    )

    layer_levels = {'CLOUD': 0, 'EDGE': 1, 'DEVICE': 2}

    # Extract Architecture structure
    unique_nodes = {}
    for _, row in arch_df.iterrows():
        unique_nodes[int(row['node_src'])] = row['node_src_layer']
        unique_nodes[int(row['node_dest'])] = row['node_dest_layer']
        
    layer_nodes = {'CLOUD': [], 'EDGE': [], 'DEVICE': []}
    for node_id, layer in unique_nodes.items():
        if layer in layer_nodes: layer_nodes[layer].append(node_id)
    for layer in layer_nodes: layer_nodes[layer].sort()

    node_coords = {}
    layer_y_coords = {'CLOUD': 0, 'EDGE': 250, 'DEVICE': 500}
    horizontal_spacing = 220
    
    for layer, nodes in layer_nodes.items():
        num_nodes = len(nodes)
        start_x = -((num_nodes - 1) * horizontal_spacing) / 2
        for i, node_id in enumerate(nodes):
            node_coords[node_id] = {'x': start_x + (i * horizontal_spacing), 'y': layer_y_coords.get(layer, 0)}

    arch_nodes_list = []
    for node_id, layer in unique_nodes.items():
        tasks = node_tasks_dict.get(node_id, [])
        task_count = len(tasks)
        max_freq = freq_dict.get(node_id, 1) 
        total_cores = cores_dict.get(node_id, 1)
        node_energy_data = energy_dict.get(node_id, {})
        energy_val = node_energy_data.get('overall', 0.0)
        
        status_str = str(status_dict.get(node_id, 'Off')).strip().upper()
        
        if status_str in ['FAILED', 'FAIL']:
            status_text = "Failed"
            status_icon = "🔴"
            is_active = False
        elif status_str == 'ON' or task_count > 0:
            status_text = "Working" if task_count > 0 else "Idle"
            status_icon = "🟢"
            is_active = True
        else:
            status_text = "Off"
            status_icon = "⚪"
            is_active = False
            
        ratio = max(0.0, min(1.0, (energy_val - global_min_e) / (global_max_e - global_min_e))) if global_max_e > global_min_e else 0.5
        todo_icon = "📋" 
        
        label = f"<b>Node {node_id}</b> <i>[{layer}]</i>\n\n───────\n\n{status_icon} <b>{status_text.upper()}</b>\n\n{todo_icon} {task_count}     ⚡ {energy_val:.1f}"
        
        if is_active and task_count > 0:
            h = 0.555 - (ratio * 0.555)
            r_bg, g_bg, b_bg = [int(x * 255) for x in colorsys.hls_to_rgb(h, 0.90, 0.85)]
            r_bd, g_bd, b_bd = [int(x * 255) for x in colorsys.hls_to_rgb(h, 0.40, 0.85)]
            bg_color, border_color, font_color = f'rgb({r_bg}, {g_bg}, {b_bg})', f'rgb({r_bd}, {g_bd}, {b_bd})', '#1e293b'
            border_width, dashes = 2, False
        elif is_active:
            bg_color, border_color, font_color = '#fdfdfd', '#cbd5e1', '#64748b'
            border_width, dashes = 2, False
        else:
            bg_color, border_color, font_color = '#fdfdfd', '#cbd5e1', '#94a3b8'
            border_width, dashes = 1, [5, 5]
        
        arch_nodes_list.append({
            'id': node_id, 'label': label, 'level': layer_levels.get(layer, 0), 'shape': 'box', 'layer': layer,
            'color': {'background': bg_color, 'border': border_color}, 
            'font': {'multi': 'html', 'color': font_color, 'face': 'Inter', 'size': 18},
            'borderWidth': border_width, 'shapeProperties': {'borderDashes': dashes, 'borderRadius': 8},
            'margin': {'top': 20, 'right': 15, 'bottom': 20, 'left': 15},
            'tasks': tasks, 'energy': node_energy_data, 'max_freq': max_freq, 'cores': total_cores,
            'x': node_coords.get(node_id, {}).get('x', 0), 'y': node_coords.get(node_id, {}).get('y', 0)
        })

    # Architecture Links
    edge_weights = {(int(row['src']), int(row['dest'])): float(row['weight']) for _, row in edges_df.iterrows()} if 'weight' in edges_df.columns else {}
    
    active_edges_info = {}
    if not mapping_df.empty:
        for _, row in mapping_df.iterrows():
            src_node, target_node = int(row['src_node']), int(row['target_node'])
            if src_node != target_node:
                pair = (src_node, target_node)
                src_task, target_task = int(row['src_task']), int(row['target_task'])
                weight = edge_weights.get((src_task, target_task), 0.0)
                
                if pair not in active_edges_info: active_edges_info[pair] = []
                active_edges_info[pair].append({'src_task': src_task, 'target_task': target_task, 'weight': weight})

    arch_edges_list = []
    added_edges = set()
    for _, row in arch_df.iterrows():
        s, d = int(row['node_src']), int(row['node_dest'])
        pair = (s, d)
        if pair in added_edges: continue
        added_edges.add(pair)
        
        eid = f"arch_edge_{s}_{d}"
        if pair in active_edges_info:
            info = active_edges_info[pair]
            arch_edges_list.append({
                'id': eid, 'from': s, 'to': d, 'arrows': 'to', 
                'color': {'color': '#ff5722', 'highlight': '#dd2c00'},
                'width': min(1 + (len(info) * 0.8), 10), 'communications': info
            })
            del active_edges_info[pair]
        else:
            arch_edges_list.append({
                'id': eid, 'from': s, 'to': d, 'arrows': 'to', 
                'color': {'color': '#cccccc', 'highlight': '#aaaaaa'},
                'width': 1, 'dashes': True
            })

    for pair, info in active_edges_info.items():
        arch_edges_list.append({
            'id': f"arch_edge_{pair[0]}_{pair[1]}", 'from': pair[0], 'to': pair[1], 'arrows': 'to', 
            'color': {'color': '#ff5722', 'highlight': '#dd2c00'}, 
            'width': min(1 + (len(info) * 0.8), 10), 'communications': info
        })

    # Task Graph
    unique_tasks = set(edges_df['src']).union(set(edges_df['dest']))
    task_nodes_list = [{'id': int(t), 'label': str(t), 'shape': 'circle', 'color': {'background': '#e3f2fd', 'border': '#90caf9'}} for t in unique_tasks]
    task_edges_list = [{
        'id': f"task_edge_{int(row['src'])}_{int(row['dest'])}", 'from': int(row['src']), 'to': int(row['dest']), 'arrows': 'to', 
        'color': {'color': '#90caf9'}, 'width': max(1, min(row.get('weight', 1) * 0.1, 5))
    } for _, row in edges_df.iterrows()]

    all_steps_data[scenario_id] = {
        'arch_nodes': arch_nodes_list,
        'arch_edges': arch_edges_list,
        'task_nodes': task_nodes_list,
        'task_edges': task_edges_list,
        'summary': summary_data
    }

# =====================================================================
# --- Write Separated Files (Clean Code Implementation) ---
# =====================================================================

all_steps_json = json.dumps(all_steps_data)

# 1. Write data.js
data_js_content = f"const stepsData = {all_steps_json};\n"
with open(os.path.join(parent_folder, 'data.js'), 'w', encoding='utf-8') as f:
    f.write(data_js_content)

# 2. Write style.css
css_content = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* --- CSS Variables for Light/Dark Theme --- */
:root {
    --bg-main: #f8fafc;
    --bg-card: #ffffff;
    --bg-panel: rgba(255, 255, 255, 0.98);
    --bg-hover: rgba(0, 0, 0, 0.03);
    --bg-item: linear-gradient(to bottom, #ffffff, #f8fafc);
    --bg-graph: #f1f5f9;
    --text-heading: #0f172a;
    --text-main: #334155;
    --text-muted: #64748b;
    --border-color: #e2e8f0;
    --border-light: #cbd5e1;
    --bg-tooltip: #1e293b;
    --text-tooltip: #f8fafc;
    --text-tooltip-strong: #94a3b8;
}

[data-theme="dark"] {
    --bg-main: #0f172a;
    --bg-card: #1e293b;
    --bg-panel: rgba(30, 41, 59, 0.98);
    --bg-hover: rgba(255, 255, 255, 0.05);
    --bg-item: linear-gradient(to bottom, #1e293b, #0f172a);
    --bg-graph: #020617; 
    --text-heading: #f8fafc;
    --text-main: #cbd5e1;
    --text-muted: #94a3b8;
    --border-color: #334155;
    --border-light: #475569;
    --bg-tooltip: #f8fafc;
    --text-tooltip: #0f172a;
    --text-tooltip-strong: #475569;
}

* { box-sizing: border-box; }
body { font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background-color: var(--bg-main); margin: 0; padding: 25px; color: var(--text-main); transition: background-color 0.3s, color 0.3s; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border-light); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }

h2 { text-align: center; color: var(--text-heading); margin-bottom: 5px; font-weight: 700; letter-spacing: -0.5px; font-size: 28px; transition: color 0.3s; }
p.subtitle { text-align: center; color: var(--text-muted); margin-top: 0; margin-bottom: 25px; font-size: 15px; font-weight: 400; transition: color 0.3s; }

/* --- DASHBOARD HEADER CSS --- */
.dashboard-header { display: flex; gap: 20px; margin-bottom: 25px; align-items: stretch; width: 100%; }
.dashboard-card { background: var(--bg-card); border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03); border: 1px solid var(--border-color); display: flex; overflow: hidden; transition: background-color 0.3s, border-color 0.3s; }

.summary-card { flex-direction: column; width: 280px; flex-shrink: 0; padding: 16px 20px; }
.controls-card { flex: 1; flex-direction: column; justify-content: center; padding: 16px 0; } 
.legends-card { flex-direction: row; flex-shrink: 0; }

.control-section { width: 100%; padding: 0 20px; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.control-section:first-child { border-bottom: 1px dashed var(--border-color); padding-bottom: 16px; margin-bottom: 16px; }

.legend-section { padding: 16px 20px; display: flex; flex-direction: column; justify-content: flex-start; }
.legend-section:first-child { border-right: 1px solid var(--border-color); }

.section-heading { font-size: 11px; font-weight: 700; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 12px 0; width: 100%; text-align: left; }
.control-section .section-heading { text-align: center; }

/* --- SYSTEM MANAGER NODE INJECTION PANEL --- */
#edge-node-controls { display: flex; flex-direction: row; flex-wrap: wrap; justify-content: center; gap: 12px; width: 100%; }

.node-control-item { display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 12px; border-radius: 10px; border: 1px solid var(--border-color); background: var(--bg-item); box-shadow: 0 2px 4px rgba(0,0,0,0.02); transition: all 0.3s ease; position: relative; overflow: hidden; min-width: 140px; }
.node-control-item:hover { transform: translateY(-2px); box-shadow: 0 6px 12px -2px rgba(0,0,0,0.05); border-color: var(--border-light); }
.node-control-item.failed-state { background: linear-gradient(to bottom, #fff1f2, #ffe4e6); border-color: #fda4af; box-shadow: 0 4px 12px rgba(225, 29, 72, 0.1); }

.node-info-wrapper { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; width: 100%; justify-content: center; }
.node-id-badge { color: var(--text-heading); font-family: 'Inter', sans-serif; font-weight: 700; font-size: 14px; letter-spacing: 0.5px; transition: color 0.3s; }
.node-control-item.failed-state .node-id-badge { color: #be123c; }

.status-indicator { display: flex; align-items: center; justify-content: center; padding: 4px 8px; border-radius: 12px; background: #d1fae5; color: #047857; font-size: 10px; font-weight: 700; gap: 4px; text-transform: uppercase; }
.node-control-item.failed-state .status-indicator { background: #ffe4e6; color: #be123c; }

.status-dot { width: 6px; height: 6px; border-radius: 50%; background: #10b981; box-shadow: 0 0 4px #10b981; }
.node-control-item.failed-state .status-dot { background: #e11d48; box-shadow: 0 0 6px #e11d48; animation: pulse 1.5s infinite; }

.sys-btn { width: 100%; padding: 8px; font-size: 11px; font-weight: 700; border-radius: 8px; cursor: pointer; text-transform: uppercase; border: 1px solid transparent; transition: all 0.2s; letter-spacing: 0.5px; }
.trigger-fail-btn { background: var(--bg-card); color: var(--text-muted); border-color: var(--border-color); box-shadow: 0 1px 2px rgba(0,0,0,0.05); }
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

.step-btn { padding: 6px 12px; font-size: 13px; cursor: pointer; border-radius: 20px; border: 1px solid transparent; transition: all 0.2s ease; font-weight: 600; }

#view-toggles { display: flex; justify-content: center; gap: 20px; margin: 0; align-items: center; }
.toggle-control { display: flex; align-items: center; gap: 8px; font-size: 14px; color: var(--text-muted); font-weight: 600; cursor: pointer; user-select: none; transition: color 0.3s; }
.toggle-control input { display: none; }
.slider { width: 40px; height: 22px; background-color: var(--border-light); border-radius: 22px; position: relative; transition: 0.3s; flex-shrink: 0; }
.slider::before { content: ''; position: absolute; width: 16px; height: 16px; border-radius: 50%; left: 3px; bottom: 3px; background-color: white; transition: 0.3s; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
.toggle-control input:checked + .slider { background-color: #3b82f6; }
.toggle-control input:checked + .slider::before { transform: translateX(18px); }

.legend-item { display: flex; align-items: center; font-size: 13px; color: var(--text-main); font-weight: 500; margin-bottom: 8px; transition: color 0.3s; }
.legend-item:last-child { margin-bottom: 0; }
.color-box { width: 14px; height: 14px; border-radius: 4px; margin-right: 10px; }
.line-box { width: 20px; height: 2px; margin-right: 10px; }
.dashed-box { width: 14px; height: 14px; border-radius: 4px; margin-right: 10px; border: 2px dashed var(--text-muted); background-color: var(--bg-main); transition: border-color 0.3s, background-color 0.3s;}

/* --- MAIN CONTAINERS --- */
#main-container { display: flex; gap: 20px; width: 100%; height: calc(100vh - 240px); min-height: 650px; }
.card-wrapper { position: relative; background: var(--bg-card); border-radius: 16px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03); border: 1px solid var(--border-color); display: flex; flex-direction: column; gap: 12px; transition: width 0.3s ease, background-color 0.3s, border-color 0.3s; }
#arch-container-wrapper { width: 60%; height: 100%; }
#task-container-wrapper { width: 40%; height: 100%; }

#network-graph, #task-graph { width: 100%; flex: 1; border-radius: 10px; background-color: var(--bg-graph); border: 1px solid var(--border-color); overflow: hidden; transition: background-color 0.3s, border-color 0.3s; }
h3.section-title { margin: 0; color: var(--text-heading); font-size: 18px; font-weight: 600; letter-spacing: -0.3px; transition: color 0.3s; }

#summary-panel { width: 100%; background: transparent; display: flex; flex-direction: column; gap: 5px; }
#summary-panel h3 { margin-top: 0; margin-bottom: 5px; color: var(--text-heading); border-bottom: 2px solid #3b82f6; padding-bottom: 8px; font-size: 15px; font-weight: 600; line-height: 1.2; transition: color 0.3s; }

/* --- POPUP INFO PANEL --- */
#info-panel { display: none; position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 750px; max-width: 90vw; max-height: 85vh; overflow-y: auto; background-color: var(--bg-panel); border: 1px solid var(--border-color); border-radius: 16px; padding: 24px; padding-bottom: 60px; box-shadow: 0 20px 40px -5px rgba(0,0,0,0.15); z-index: 1000; backdrop-filter: blur(12px); pointer-events: auto; transition: background-color 0.3s, border-color 0.3s; }
#info-panel h3 { margin-top: 0; margin-bottom: 15px; color: var(--text-heading); border-bottom: 2px solid #eab308; padding-bottom: 8px; font-size: 16px; font-weight: 600; transition: color 0.3s; }
#info-panel h4 { margin-top: 15px; margin-bottom: 10px; color: var(--text-main); border-bottom: 1px solid var(--border-color); padding-bottom: 5px; font-size: 14px; font-weight: 500; transition: color 0.3s, border-color 0.3s; }

.metric-row { display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 13px; color: var(--text-main); transition: color 0.3s; }
.metric-row span:first-child { font-weight: 600; color: var(--text-muted); transition: color 0.3s; }

.task-card { border-radius: 8px; padding: 12px; margin-bottom: 10px; font-size: 13px; transition: 0.2s; box-shadow: 0 1px 2px rgba(0,0,0,0.05); }
.task-card strong { font-weight: 600; }

/* CROWN VIEW CSS */
.crown-container { display: flex; flex-direction: column; gap: 8px; margin-top: 10px; width: 100%; overflow-x: auto; padding-bottom: 10px; }
.crown-level { display: flex; justify-content: center; gap: 4px; min-width: max-content; align-items: stretch; }
.crown-group { flex: 1; border: 1px solid var(--border-light); border-radius: 4px; padding: 4px; background: var(--bg-hover); display: flex; flex-direction: column; align-items: center; justify-content: flex-end; min-width: 40px; transition: border-color 0.3s, background-color 0.3s;}
.crown-group-title { font-size: 11px; color: var(--text-muted); font-weight: 800; width: 100%; text-align: center; margin-bottom: 4px; line-height: 1.2; border-bottom: 1px solid var(--border-color); padding-bottom: 2px; transition: color 0.3s, border-color 0.3s;}

.crown-tasks-wrapper { width: 100%; display: flex; flex-direction: column; justify-content: flex-end; gap: 2px; }
.crown-task { display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 3px; font-weight: 600; text-align: center; width: 100%; box-shadow: 0 1px 2px rgba(0,0,0,0.1); border: 1px solid rgba(255,255,255,0.1); position: relative; cursor: pointer; overflow: visible; flex-shrink: 0; box-sizing: border-box; transition: all 0.3s ease;}

/* GLOBAL TOOLTIP CSS */
#global-tooltip { position: fixed; background: var(--bg-tooltip); color: var(--text-tooltip); padding: 8px 12px; border-radius: 6px; font-size: 12px; font-weight: 500; text-align: left; white-space: nowrap; z-index: 999999; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.2); pointer-events: none; display: none; transform: translate(-50%, -100%); transition: background-color 0.3s, color 0.3s;}
#global-tooltip strong { color: var(--text-tooltip-strong); font-weight: 600; transition: color 0.3s; }
.crown-task:hover { z-index: 9999; }

.close-btn { float: right; cursor: pointer; color: var(--text-muted); font-size: 20px; line-height: 20px; pointer-events: auto; padding: 5px; margin: -5px -5px 0 0; transition: color 0.3s; }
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

// Global State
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

// THEME TOGGLE LOGIC
window.toggleTheme = function(isDark) {
    if (isDark) {
        document.body.setAttribute('data-theme', 'dark');
        localStorage.setItem('theme', 'dark');
    } else {
        document.body.removeAttribute('data-theme');
        localStorage.setItem('theme', 'light');
    }
};

document.addEventListener('DOMContentLoaded', () => {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        let el = document.getElementById('toggle-theme');
        if (el) el.checked = true;
        document.body.setAttribute('data-theme', 'dark');
    }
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
    document.getElementById('global-tooltip').style.display = 'none';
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

window.initControlPanel = function() {
    let baseStep = stepNames.find(s => {
        let failedNode = stepsData[s].summary.failed_node;
        return failedNode === null || failedNode === undefined || isNaN(failedNode);
    }) || stepNames[0];
    
    let baseData = stepsData[baseStep];
    let edgeNodeIds = new Set();
    
    if (baseData && baseData.arch_nodes) {
        baseData.arch_nodes.forEach(n => {
            if(n.layer === 'EDGE') edgeNodeIds.add(n.id);
        });
    }
    
    let controlsHtml = '<div id="edge-node-controls">';
    let edgeArr = Array.from(edgeNodeIds).sort((a,b) => a-b);
    
    edgeArr.forEach(nodeId => {
        let stepForNode = stepNames.find(s => stepsData[s].summary.failed_node === nodeId);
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
    
    if (edgeArr.length === 0) {
        controlsHtml = '<div style="color: var(--text-muted); font-size: 13px; padding: 15px; text-align: center;">No Edge Node scenarios available.</div>';
    } else {
        if (baseStep) {
            controlsHtml += `
                <div class="restore-all-wrapper">
                    <button class="restore-all-btn" onclick="loadStep('${baseStep}')">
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
    let data = stepsData[stepName];
    let failedNode = data.summary.failed_node;
    
    // Reset all
    document.querySelectorAll('.node-control-item').forEach(item => {
        item.classList.remove('failed-state');
        let nodeId = parseInt(item.id.replace('control-item-', ''));
        let btn = document.getElementById('btn-fail-' + nodeId);
        let txt = document.getElementById('status-text-' + nodeId);
        if(btn) { btn.innerText = 'Inject Fault'; btn.disabled = false; }
        if(txt) { txt.innerText = 'Healthy'; }
    });
    
    // Apply failed state
    if (failedNode !== null && failedNode !== undefined && !isNaN(failedNode)) {
        let activeItem = document.getElementById('control-item-' + failedNode);
        if (activeItem) {
            activeItem.classList.add('failed-state');
            let btn = document.getElementById('btn-fail-' + failedNode);
            let txt = document.getElementById('status-text-' + failedNode);
            if(btn) { btn.innerText = 'System Failed'; btn.disabled = true; }
            if(txt) { txt.innerText = 'Offline'; }
        }
    }
    
    let titleContext = (failedNode === null || failedNode === undefined || isNaN(failedNode)) ? "Fault-Free Baseline" : "Node " + failedNode + " Failed";
    document.getElementById('current-step-title').innerText = "Physical Architecture (" + titleContext + ") - " + stepName;
    
    document.getElementById('info-panel').style.display = 'none';
    window.hideGlobalTooltip();
    window.currentNodeId = null;

    arch_nodes.clear(); arch_nodes.add(data.arch_nodes);
    arch_edges.clear(); arch_edges.add(data.arch_edges);
    task_nodes.clear(); task_nodes.add(data.task_nodes);
    task_edges.clear(); task_edges.add(data.task_edges);

    arch_network.fit({animation: true});
    task_network.fit({animation: true});

    var sum = data.summary;
    var summaryHtml = `
        <div class='metric-row'><span>Status:</span> <span style="color: #27ae60; font-weight:bold; text-transform: uppercase;">${sum.status}</span></div>
        <div class='metric-row'><span>Method:</span> <span><span style="color: var(--text-heading); font-weight:600;">${sum.method}</span> <span style="font-size:10px; color:var(--text-muted);">(${sum.method_type})</span></span></div>
        <div class='metric-row'><span>Preserve Mapping:</span> <span>${sum.preserve_mapping_level}</span></div>
        <div class='metric-row'><span>Time:</span> <span>${parseFloat(sum.time).toFixed(4)} s</span></div>
        <div class='metric-row'><span>Deadline:</span> <span>${parseFloat(sum.deadline).toFixed(2)} s</span></div>
        <div class='metric-row'><span>Objective Value:</span> <span>${parseFloat(sum.objective_value).toFixed(2)}</span></div>
        <div style="margin: 8px 0; border-top: 1px solid var(--border-color);"></div>
        <div class='metric-row'><span>Overall Energy:</span> <span>${parseFloat(sum.overall).toFixed(2)}</span></div>
        <div class='metric-row'><span>Computation:</span> <span>${parseFloat(sum.computation).toFixed(2)}</span></div>
        <div class='metric-row'><span>Communication:</span> <span>${parseFloat(sum.communication).toFixed(2)}</span></div>
        <div class='metric-row'><span>Base Energy:</span> <span>${parseFloat(sum.base_energy).toFixed(2)}</span></div>
    `;
    document.getElementById('summary-content').innerHTML = summaryHtml;
};

window.renderNodeDetails = function(nodeId) {
    var panel = document.getElementById('info-panel');
    var clickedNode = arch_nodes.get(nodeId);
    if(!clickedNode) return;

    var tasks = clickedNode.tasks; 
    var energy = clickedNode.energy; // This is the node_energy_dict payload
    var maxFreq = clickedNode.max_freq || 1;
    var totalCores = clickedNode.cores || 1;
    
    var activeStepData = stepsData[window.currentStepLoaded];
    var deadline = parseFloat(activeStepData.summary.deadline) || 1.0;
    var isProportional = window.isExecutionTimeView === true;
    
    var updateArray = [];
    task_nodes.forEach(function(node) { updateArray.push({id: node.id, color: {background: '#e3f2fd', border: '#90caf9'}}); });
    task_nodes.update(updateArray);

    if (tasks && tasks.length > 0) {
        var highlightArray = [];
        var taskIds = [];
        tasks.forEach(function(t) {
            taskIds.push(t.task);
            if (t.task_type === 'TRANSFER') highlightArray.push({id: t.task, color: {background: '#e040fb', border: '#aa00ff'}}); 
            else highlightArray.push({id: t.task, color: {background: '#ffeb3b', border: '#f57f17'}}); 
        });
        task_nodes.update(highlightArray);
        task_network.fit({nodes: taskIds, animation: true});
    }

    var html = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; border-bottom: 2px solid #eab308; padding-bottom: 8px;">
            <h3 style="margin: 0; border: none; padding: 0;">Node ${nodeId} Details</h3>
            <div style="display: flex; align-items: center; gap: 20px;">
                <label class="toggle-control" style="font-size: 13px; margin: 0; padding-right: 15px; border-right: 1px solid var(--border-light);" title="Scale tasks by Execution Time">
                    <input type="checkbox" onchange="window.isExecutionTimeView = this.checked; window.reRenderCurrentNode();" ${isProportional ? "checked" : ""}>
                    <span class="slider"></span>
                    Execution Time
                </label>
                <button id="crown-btn" class="step-btn" style="padding: 6px 10px; font-size: 13px; margin: 0; background: #3b82f6; color: white; border-color: #3b82f6;" onclick="toggleCrownView()">List View</button>
            </div>
        </div>
    `;
    
    if (energy && Object.keys(energy).length > 0) {
        html += "<h4>Node Energy Metrics</h4>";
        html += "<div class='metric-row'><span>Overall:</span> <span>" + (parseFloat(energy.overall) || 0).toFixed(2) + "</span></div>";
        html += "<div class='metric-row'><span>Power:</span> <span>" + (parseFloat(energy.power) || 0).toFixed(2) + "</span></div>";
        html += "<div class='metric-row'><span>Computation:</span> <span>" + (parseFloat(energy.computation) || 0).toFixed(2) + "</span></div>";
        html += "<div class='metric-row'><span>Communication:</span> <span>" + (parseFloat(energy.communication) || 0).toFixed(2) + "</span></div>";
        html += "<div class='metric-row'><span>Base Energy:</span> <span>" + (parseFloat(energy.base_energy) || 0).toFixed(2) + "</span></div>";
    }
    
    html += "<div id='list-view-content' style='display: none;'>";
    html += "<h4>Assigned Tasks (" + (tasks ? tasks.length : 0) + ")</h4>";
    
    if (tasks && tasks.length > 0) {
        tasks.sort((a, b) => a.group - b.group);
        for (var i = 0; i < tasks.length; i++) {
            let freq = tasks[i].frequency;
            // Max level is frequencies - 1
            let maxLevel = Math.max(1, maxFreq - 1);
            let ratio = Math.max(0, Math.min(1, freq / maxLevel));
            let lightness = 95 - (ratio * 60);
            let bgColor = "hsl(0, 100%, " + lightness + "%)";
            let textColor = lightness < 60 ? 'white' : '#2c3e50';

            let taskName = (tasks[i].task_name && tasks[i].task_name !== 'UNKNOWN') ? " (" + tasks[i].task_name + ")" : "";
            let taskType = tasks[i].task_type || 'UNKNOWN';
            
            let execTime = tasks[i].execution_time || 0;
            let execRatio = Math.max(0, Math.min(100, (execTime / deadline) * 100)).toFixed(1);
            let taskEnergy = tasks[i].energy || 0;
            let pBarColor = lightness < 60 ? '#ffffff' : '#3b82f6';

            html += "<div class='task-card' style='background-color: var(--bg-card); border: 1px solid var(--border-color);'>" +
                        "<div style='color: var(--text-heading);'><strong>Task ID:</strong> " + tasks[i].task + taskName + "</div>" +
                        "<div style='color: var(--text-heading);'><strong>Type:</strong> " + taskType + "</div>" +
                        "<div style='color: var(--text-heading);'><strong>Core Group:</strong> " + tasks[i].group + "</div>" +
                        "<div style='color: var(--text-heading);'><strong>Frequency:</strong> " + tasks[i].frequency + " / " + maxLevel + "</div>" +
                        "<div style='color: var(--text-heading); margin-top: 4px;'><strong>Execution Time:</strong> " + execTime.toFixed(4) + "s (" + execRatio + "% of Deadline)</div>" +
                        "<div style='color: var(--text-heading); margin-top: 4px;'><strong>Energy Consumed:</strong> " + taskEnergy.toFixed(4) + " J</div>" +
                        "<div style='width: 100%; background-color: rgba(0,0,0,0.1); border-radius: 4px; height: 6px; margin-top: 6px;'><div style='width: " + execRatio + "%; background-color: #3b82f6; height: 100%; border-radius: 4px;'></div></div>" +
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
                    let taskEnergy = t.energy || 0;
                    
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
                    
                    let hoverText = "<strong>Task:</strong> " + t.task + "<br><strong>Name:</strong> " + (t.task_name || 'UNKNOWN') + "<br><strong>Type:</strong> " + (t.task_type || 'UNKNOWN') + "<br><strong>Group:</strong> " + t.group + "<br><strong>Freq:</strong> " + t.frequency + "Hz<br><strong>Exec:</strong> " + execTime.toFixed(4) + "s (" + execRatio + "%)<br><strong>Energy:</strong> " + taskEnergy.toFixed(4) + " J";
                    let safeHoverText = hoverText.replace(/'/g, "&apos;").replace(/"/g, "&quot;");
                    
                    html += "<div class='crown-task' style='background-color: " + bgColor + "; color: " + textColor + "; " + taskStyle + "' onmousemove='window.showGlobalTooltip(event, \"" + safeHoverText + "\")' onmouseleave='window.hideGlobalTooltip()'>";
                    html += "<span style='font-size: 13px; font-weight: 700; line-height: 1.1;'>T" + t.task + "</span>";
                    html += innerLabel;
                    html += "</div>";
                });
                
                html += "</div></div>"; 
                if (level === maxHierarchyLevel) {
                    html += "<div style='display: flex; justify-content: center; margin-top: 2px;' title='CPU Core'><svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='4' y='4' width='16' height='16' rx='2' ry='2'></rect><rect x='9' y='9' width='6' height='6'></rect><line x1='9' y1='1' x2='9' y2='4'></line><line x1='15' y1='1' x2='15' y2='4'></line><line x1='9' y1='20' x2='9' y2='23'></line><line x1='15' y1='20' x2='15' y2='23'></line><line x1='20' y1='9' x2='23' y2='9'></line><line x1='20' y1='14' x2='23' y2='14'></line><line x1='1' y1='9' x2='4' y2='9'></line><line x1='1' y1='14' x2='4' y2='14'></line></svg></div>";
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

    document.getElementById('info-content').innerHTML = html;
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
            var sumWeights = 0;
            comms.forEach(c => sumWeights += c.weight);
            
            var html = "<h3>Link " + clickedEdge.from + " &rarr; " + clickedEdge.to + "</h3>";
            html += "<h4>Summary</h4>";
            html += "<div class='metric-row'><span>Total Comm Tasks:</span> <span>" + comms.length + "</span></div>";
            html += "<div class='metric-row'><span>Total Weight:</span> <span>" + sumWeights.toFixed(4) + "</span></div>";
            html += "<h4>Communication Details</h4>";
            
            comms.forEach(c => {
                html += "<div class='task-card' style='background-color: var(--bg-card); border: 1px solid var(--border-color); margin-bottom: 5px; padding: 8px;'>";
                html += "<div style='color: var(--text-heading);'><strong>Task " + c.src_task + " &rarr; Task " + c.target_task + "</strong></div>";
                html += "<div style='color: #e84118; margin-top: 5px;'><strong>Weight: " + c.weight.toFixed(4) + "</strong></div>";
                html += "</div>";
            });
            
            document.getElementById('info-content').innerHTML = html;
            panel.style.display = 'block';
            
            var updateArray = [];
            task_nodes.forEach(function(node) { updateArray.push({id: node.id, color: {background: '#e3f2fd', border: '#90caf9'}}); });
            task_nodes.update(updateArray);

            var resetEdges = [];
            task_edges.forEach(function(edge) { resetEdges.push({id: edge.id, color: {color: '#90caf9'}}); });
            task_edges.update(resetEdges);
            
            var highlightEdges = [];
            var taskIds = [];
            comms.forEach(c => {
                if (c.src_task !== undefined && c.target_task !== undefined) {
                    highlightEdges.push({id: "task_edge_" + c.src_task + "_" + c.target_task, color: {color: '#ff5722'}}); 
                    taskIds.push(c.src_task);
                    taskIds.push(c.target_task);
                }
            });
            task_edges.update(highlightEdges);
            task_network.fit({nodes: taskIds, animation: true});
            
        } else {
            panel.style.display = 'none';
        }
    } else {
        window.currentNodeId = null;
        panel.style.display = 'none';
        var updateArray = [];
        task_nodes.forEach(function(node) { updateArray.push({id: node.id, color: {background: '#e3f2fd', border: '#90caf9'}}); });
        task_nodes.update(updateArray);
        var resetEdges = [];
        task_edges.forEach(function(edge) { resetEdges.push({id: edge.id, color: {color: '#90caf9'}}); });
        task_edges.update(resetEdges);
        task_network.fit({animation: true});
    }
});

// Initialize on Load
if(stepNames.length > 0) {
    window.initControlPanel();
    let baseStep = stepNames.find(s => {
        let failedNode = stepsData[s].summary.failed_node;
        return failedNode === null || failedNode === undefined || isNaN(failedNode);
    }) || stepNames[0];
    loadStep(baseStep);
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
                    <div style="width: 1px; height: 24px; background: var(--border-light); margin: 0 10px;"></div>
                    <label class="toggle-control" title="Toggle Light/Dark Theme">
                        <input type="checkbox" id="toggle-theme" onchange="toggleTheme(this.checked)">
                        <span class="slider" style="background-color: var(--border-light);"></span>
                        Dark Mode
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