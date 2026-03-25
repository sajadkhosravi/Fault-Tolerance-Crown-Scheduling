import os
import glob
import pandas as pd
import json
import re
import sys

# Find all STEP folders and sort them numerically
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
step_folders.sort(key=lambda x: int(re.search(r'\d+', os.path.basename(x)).group()) if re.search(r'\d+', os.path.basename(x)) else 0)

if not step_folders:
    print("No STEP folders found. Please ensure the script is in the same directory as the STEP folders.")
    exit()

all_steps_data = {}

print(f"Found {len(step_folders)} step folders. Processing...")

for step_dir in step_folders:
    try:
        # 1. Load data for the current step
        arch_df = pd.read_csv(os.path.join(step_dir, 'architecture.csv'))
        mapping_df = pd.read_csv(os.path.join(step_dir, 'edge_mapping_output.csv'))
        status_df = pd.read_csv(os.path.join(step_dir, 'node_status.csv'))
        task_mapping_df = pd.read_csv(os.path.join(step_dir, 'mapping.csv'))
        energy_df = pd.read_csv(os.path.join(step_dir, 'nodes_energy.csv'))
        opt_time_df = pd.read_csv(os.path.join(step_dir, 'opt_time.csv'))
        overall_energy_df = pd.read_csv(os.path.join(step_dir, 'overall_energy.csv'))
        edges_df = pd.read_csv(os.path.join(step_dir, 'edges.csv'))
        dvfs_df = pd.read_csv(os.path.join(step_dir, 'DVFS.csv'))
    except Exception as e:
        print(f"Skipping {step_dir} due to missing files or error: {e}")
        continue

    # Extract dynamic column name for frequencies in case of typos in the CSV
    freq_col = [c for c in dvfs_df.columns if 'quenc' in c][0]
    dvfs_dict = dvfs_df.set_index('node')[freq_col].to_dict()

    # --- Extract Global Summary Stats ---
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

    # --- Process Task Mappings ---
    mapped_tasks = task_mapping_df[task_mapping_df['solution_value'] == 1.0]
    
    # FIXED: Added include_groups=False to silence the Pandas Deprecation Warning
    node_tasks_dict = (
        mapped_tasks.groupby('node')
        .apply(lambda x: x[['task', 'group', 'frequency']].to_dict('records'), include_groups=False)
        .to_dict()
    )

    # --- Process Node Energy & Status ---
    energy_dict = energy_df.set_index('node')[['computation', 'base_power', 'communication', 'overall', 'power']].to_dict('index')
    status_dict = {i: row['solution_value'] for i, row in status_df.iterrows()}

    layer_levels = {'CLOUD': 0, 'EDGE': 1, 'DEVICE': 2}
    layer_colors_active = {'CLOUD': '#b2ebf2', 'EDGE': '#fff59d', 'DEVICE': '#c8e6c9'}
    layer_borders_active = {'CLOUD': '#00acc1', 'EDGE': '#fbc02d', 'DEVICE': '#43a047'}

    # 2. Build Architecture Nodes
    arch_nodes_dict = {}
    for _, row in arch_df.iterrows():
        src, src_layer = int(row['node_src']), row['node_src_layer']
        dest, dest_layer = int(row['node_dest']), row['node_dest_layer']
        
        for node_id, layer in [(src, src_layer), (dest, dest_layer)]:
            if node_id not in arch_nodes_dict:
                is_active = status_dict.get(node_id, 0.0) > 0.5
                tasks = node_tasks_dict.get(node_id, [])
                task_count = len(tasks)
                energy_data = energy_dict.get(node_id, {'computation': 0, 'base_power': 0, 'communication': 0, 'overall': 0, 'power': 0})
                max_freq = dvfs_dict.get(node_id, 1) 
                
                label = f"Node {node_id}\n({layer})\nTasks: {task_count}\nEnergy: {energy_data['overall']:.1f}"
                
                if is_active:
                    bg_color, border_color, font_color = layer_colors_active[layer], layer_borders_active[layer], '#333333'
                    border_width, dashes = 2, False
                else:
                    bg_color, border_color, font_color = '#fdfdfd', '#bbbbbb', '#aaaaaa'
                    border_width, dashes = 1, [5, 5]
                
                arch_nodes_dict[node_id] = {
                    'id': node_id, 'label': label, 'level': layer_levels[layer], 'shape': 'box', 
                    'color': {'background': bg_color, 'border': border_color}, 'font': {'color': font_color},
                    'borderWidth': border_width, 'shapeProperties': {'borderDashes': dashes},
                    'tasks': tasks, 'energy': energy_data, 'max_freq': max_freq 
                }
    arch_nodes_list = list(arch_nodes_dict.values())

    # 3. Build Architecture Links
    active_edges_counts = {}
    for _, row in mapping_df.iterrows():
        src, target = int(row['src_node']), int(row['target_node'])
        if src != target:
            pair = (src, target)
            active_edges_counts[pair] = active_edges_counts.get(pair, 0) + 1

    arch_edges_list = []
    added_edges = set()
    for _, row in arch_df.iterrows():
        src, dest = int(row['node_src']), int(row['node_dest'])
        pair = (src, dest)
        if pair in added_edges: continue
        added_edges.add(pair)
        if pair in active_edges_counts:
            count = active_edges_counts[pair]
            arch_edges_list.append({
                'from': src, 'to': dest, 'arrows': 'to', 'color': {'color': '#ff5722', 'highlight': '#dd2c00'},
                'width': min(1 + (count * 0.8), 10), 'label': f"{count} Comm Tasks",
                'font': {'align': 'middle', 'color': '#d84315', 'strokeWidth': 2, 'strokeColor': '#ffffff'}
            })
            del active_edges_counts[pair]
        else:
            arch_edges_list.append({
                'from': src, 'to': dest, 'arrows': 'to', 'color': {'color': '#cccccc', 'highlight': '#aaaaaa'},
                'width': 1, 'dashes': True
            })

    for pair, count in active_edges_counts.items():
        arch_edges_list.append({
            'from': pair[0], 'to': pair[1], 'arrows': 'to', 'color': {'color': '#ff5722', 'highlight': '#dd2c00'}, 
            'width': min(1 + (count * 0.8), 10), 'label': f"{count} Comm Tasks",
            'font': {'align': 'middle', 'color': '#d84315', 'strokeWidth': 2, 'strokeColor': '#ffffff'}
        })

    # 4. Build Task Graph (DAG)
    unique_tasks = set(edges_df['src']).union(set(edges_df['dest']))
    task_nodes_list = [{'id': int(t), 'label': str(t), 'shape': 'circle', 'color': {'background': '#e3f2fd', 'border': '#90caf9'}} for t in unique_tasks]
    
    task_edges_list = [{
        'from': int(row['src']), 'to': int(row['dest']), 'arrows': 'to', 
        'color': {'color': '#90caf9'}, 'width': max(1, min(row['weight'] * 0.1, 5))
    } for _, row in edges_df.iterrows()]

    # 5. Store all processed data for this step
    step_name = os.path.basename(step_dir)
    all_steps_data[step_name] = {
        'arch_nodes': arch_nodes_list,
        'arch_edges': arch_edges_list,
        'task_nodes': task_nodes_list,
        'task_edges': task_edges_list,
        'summary': summary_data
    }

# Convert massive dict to JSON string for JS
all_steps_json = json.dumps(all_steps_data)

# Write the data to a separate JS file
data_js_content = f"const stepsData = {all_steps_json};\n"
data_js_file = os.path.join(parent_folder, 'data.js')
with open(data_js_file, 'w') as f:
    f.write(data_js_content)

# --- HTML Generation ---
html_template = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Multi-Step Edge-Cloud Mapping</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style type="text/css">
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; margin: 0; padding: 20px; }}
        h2 {{ text-align: center; color: #2c3e50; margin-bottom: 5px; }}
        p.subtitle {{ text-align: center; color: #7f8c8d; margin-top: 0; margin-bottom: 15px; }}
        
        #step-controls {{ display: flex; justify-content: center; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }}
        .step-btn {{ padding: 8px 16px; border: 2px solid #3498db; background-color: white; color: #3498db; border-radius: 6px; cursor: pointer; font-weight: bold; font-size: 14px; transition: all 0.2s ease; }}
        .step-btn:hover {{ background-color: #e3f2fd; }}
        .step-btn.active {{ background-color: #3498db; color: white; box-shadow: 0 4px 6px rgba(52, 152, 219, 0.3); }}

        #main-container {{ display: flex; gap: 20px; width: 100%; height: 750px; }}
        #arch-container-wrapper {{ position: relative; width: 60%; height: 100%; }}
        #task-container-wrapper {{ position: relative; width: 40%; height: 100%; }}
        #network-graph, #task-graph {{ width: 100%; height: 100%; border: 1px solid #dcdde1; border-radius: 8px; background-color: #ffffff; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }}
        h3.section-title {{ position: absolute; top: -15px; left: 20px; background: white; padding: 0 10px; color: #34495e; font-size: 16px; font-weight: bold; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); z-index: 100; }}

        #summary-panel {{ position: absolute; top: 40px; left: 20px; width: 250px; background-color: rgba(255, 255, 255, 0.95); border: 1px solid #c8d6e5; border-radius: 8px; padding: 15px; box-shadow: 0 8px 20px rgba(0,0,0,0.15); z-index: 1000; backdrop-filter: blur(5px); }}
        #summary-panel h3 {{ margin-top: 0; margin-bottom: 10px; color: #2f3640; border-bottom: 2px solid #4cd137; padding-bottom: 5px; font-size: 16px; }}
        #summary-panel h4 {{ margin-top: 15px; margin-bottom: 8px; color: #2f3640; border-bottom: 1px solid #dcdde1; padding-bottom: 3px; font-size: 14px; }}

        #info-panel {{ display: none; position: absolute; top: 40px; right: 20px; width: 280px; max-height: 90%; overflow-y: auto; background-color: rgba(255, 255, 255, 0.95); border: 1px solid #c8d6e5; border-radius: 8px; padding: 15px; box-shadow: 0 8px 20px rgba(0,0,0,0.15); z-index: 1000; backdrop-filter: blur(5px); }}
        #info-panel h3 {{ margin-top: 0; margin-bottom: 10px; color: #2f3640; border-bottom: 2px solid #e1b12c; padding-bottom: 5px; }}
        #info-panel h4 {{ margin-top: 15px; margin-bottom: 8px; color: #2f3640; border-bottom: 1px solid #dcdde1; padding-bottom: 3px; font-size: 15px; }}
        
        .metric-row {{ display: flex; justify-content: space-between; margin-bottom: 5px; font-size: 14px; color: #353b48; }}
        .metric-row span:first-child {{ font-weight: bold; color: #576574; }}
        
        .task-card {{ border-radius: 5px; padding: 10px; margin-bottom: 10px; font-size: 14px; transition: 0.2s; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
        .task-card strong {{ font-weight: 700; }}
        
        .close-btn {{ float: right; cursor: pointer; color: #718093; font-size: 18px; line-height: 18px; }}
        .close-btn:hover {{ color: #e84118; }}

        .legend {{ display: flex; justify-content: center; gap: 15px; margin-top: 15px; flex-wrap: wrap; }}
        .legend-item {{ display: flex; align-items: center; padding: 8px 15px; border-radius: 6px; background-color: #fff; border: 1px solid #dcdde1; font-size: 14px; color: #2c3e50; box-shadow: 0 2px 4px rgba(0,0,0,0.02); }}
        .color-box {{ width: 16px; height: 16px; border-radius: 3px; margin-right: 8px; }}
        .line-box {{ width: 25px; height: 0; margin-right: 8px; }}
        .dashed-box {{ width: 16px; height: 16px; border-radius: 3px; margin-right: 8px; border: 2px dashed #bbbbbb; background-color: #fdfdfd; }}
    </style>
</head>
<body>
    <h2>Multi-Step Task Mapping Dashboard</h2>
    <p class="subtitle">Select a scenario below. Click Nodes to see Task details sorted by Core Group with Frequency Red-Shading.</p>
    
    <div id="step-controls"></div>

    <div id="main-container">
        <div id="arch-container-wrapper">
            <h3 class="section-title" id="current-step-title">Physical Architecture</h3>
            <div id="network-graph"></div>
            
            <div id="summary-panel">
                <h3>Optimization Summary</h3>
                <div id="summary-content"></div>
            </div>

            <div id="info-panel">
                <span class="close-btn" onclick="document.getElementById('info-panel').style.display='none';">&times;</span>
                <div id="info-content"></div>
            </div>
        </div>

        <div id="task-container-wrapper">
            <h3 class="section-title">Task Graph (DAG)</h3>
            <div id="task-graph"></div>
        </div>
    </div>
    
    <div class="legend">
        <div class="legend-item"><div class="color-box" style="background-color: #b2ebf2; border: 2px solid #00acc1;"></div> Active Cloud</div>
        <div class="legend-item"><div class="color-box" style="background-color: #fff59d; border: 2px solid #fbc02d;"></div> Active Edge</div>
        <div class="legend-item"><div class="color-box" style="background-color: #c8e6c9; border: 2px solid #43a047;"></div> Active Device</div>
        <div class="legend-item"><div class="dashed-box"></div> Inactive Node</div>
        <div class="legend-item"><div class="line-box" style="border-top: 2px dashed #cccccc;"></div> Passive Link</div>
        <div class="legend-item"><div class="line-box" style="border-top: 4px solid #ff5722;"></div> Active Link</div>
    </div>

    <script type="text/javascript" src="data.js"></script>
    <script type="text/javascript">
        const stepNames = Object.keys(stepsData);
        stepNames.sort((a, b) => {{
            let numA = parseInt(a.replace(/\\D/g, '')) || 0;
            let numB = parseInt(b.replace(/\\D/g, '')) || 0;
            return numA - numB;
        }});

        var arch_nodes = new vis.DataSet();
        var arch_edges = new vis.DataSet();
        var task_nodes = new vis.DataSet();
        var task_edges = new vis.DataSet();

        var arch_network = new vis.Network(document.getElementById("network-graph"), {{nodes: arch_nodes, edges: arch_edges}}, {{
            layout: {{ hierarchical: {{ direction: "UD", sortMethod: "directed", levelSeparation: 250, nodeSpacing: 100 }} }},
            physics: false, edges: {{ smooth: {{ type: 'cubicBezier', forceDirection: 'vertical', roundness: 0.4 }} }},
            interaction: {{ hover: true, zoomView: true, dragView: true }}
        }});

        var task_network = new vis.Network(document.getElementById("task-graph"), {{nodes: task_nodes, edges: task_edges}}, {{
            layout: {{ hierarchical: {{ direction: "DU", sortMethod: "directed", levelSeparation: 80, nodeSpacing: 60 }} }},
            physics: false, edges: {{ smooth: {{ type: 'cubicBezier', forceDirection: 'vertical', roundness: 0.4 }}, color: {{ inherit: false }} }},
            nodes: {{ font: {{ color: '#1565c0', face: 'Tahoma' }} }}, interaction: {{ hover: true, zoomView: true, dragView: true }}
        }});

        function loadStep(stepName) {{
            document.querySelectorAll('.step-btn').forEach(btn => btn.classList.remove('active'));
            document.getElementById('btn-' + stepName).classList.add('active');
            document.getElementById('current-step-title').innerText = "Physical Architecture (" + stepName + ")";
            document.getElementById('info-panel').style.display = 'none';

            var data = stepsData[stepName];
            
            arch_nodes.clear(); arch_nodes.add(data.arch_nodes);
            arch_edges.clear(); arch_edges.add(data.arch_edges);
            task_nodes.clear(); task_nodes.add(data.task_nodes);
            task_edges.clear(); task_edges.add(data.task_edges);

            arch_network.fit({{animation: true}});
            task_network.fit({{animation: true}});

            var sum = data.summary;
            var summaryHtml = `
                <div class='metric-row'><span>Status:</span> <span style="color: #27ae60; font-weight:bold; text-transform: uppercase;">${{sum.status}}</span></div>
                <div class='metric-row'><span>Time:</span> <span>${{parseFloat(sum.time).toFixed(2)}} s</span></div>
                <div class='metric-row'><span>Deadline:</span> <span>${{parseFloat(sum.deadline).toFixed(2)}} s</span></div>
                <div class='metric-row'><span>Objective Value:</span> <span>${{parseFloat(sum.objective_value).toFixed(2)}}</span></div>
                <h4>Overall Energy</h4>
                <div class='metric-row'><span>Overall:</span> <span>${{parseFloat(sum.overall).toFixed(2)}}</span></div>
                <div class='metric-row'><span>Power:</span> <span>${{parseFloat(sum.power).toFixed(2)}}</span></div>
                <div class='metric-row'><span>Computation:</span> <span>${{parseFloat(sum.computation).toFixed(2)}}</span></div>
                <div class='metric-row'><span>Communication:</span> <span>${{parseFloat(sum.communication).toFixed(2)}}</span></div>
                <div class='metric-row'><span>Base Energy:</span> <span>${{parseFloat(sum.base_power).toFixed(2)}}</span></div>
            `;
            document.getElementById('summary-content').innerHTML = summaryHtml;
        }}

        var controlsDiv = document.getElementById('step-controls');
        stepNames.forEach(step => {{
            let btn = document.createElement('button');
            btn.innerText = step;
            btn.id = 'btn-' + step;
            btn.className = 'step-btn';
            btn.onclick = () => loadStep(step);
            controlsDiv.appendChild(btn);
        }});

        arch_network.on("click", function (params) {{
            var panel = document.getElementById('info-panel');
            var content = document.getElementById('info-content');
            
            if (params.nodes.length > 0) {{
                var nodeId = params.nodes[0];
                var clickedNode = arch_nodes.get(nodeId);
                var tasks = clickedNode.tasks; 
                var energy = clickedNode.energy;
                var maxFreq = clickedNode.max_freq || 1;
                
                var updateArray = [];
                task_nodes.forEach(function(node) {{
                    updateArray.push({{id: node.id, color: {{background: '#e3f2fd', border: '#90caf9'}}}});
                }});
                task_nodes.update(updateArray);

                if (tasks && tasks.length > 0) {{
                    var highlightArray = [];
                    var taskIds = [];
                    tasks.forEach(function(t) {{
                        taskIds.push(t.task);
                        highlightArray.push({{id: t.task, color: {{background: '#ffeb3b', border: '#f57f17'}}}});
                    }});
                    task_nodes.update(highlightArray);
                    task_network.fit({{nodes: taskIds, animation: true}});
                }}

                var html = "<h3>Node " + nodeId + " Details</h3>";
                if (energy) {{
                    html += "<h4>Energy Metrics</h4>";
                    html += "<div class='metric-row'><span>Overall:</span> <span>" + parseFloat(energy.overall).toFixed(2) + "</span></div>";
                    html += "<div class='metric-row'><span>Power:</span> <span>" + parseFloat(energy.power).toFixed(2) + "</span></div>";
                    html += "<div class='metric-row'><span>Computation:</span> <span>" + parseFloat(energy.computation).toFixed(2) + "</span></div>";
                    html += "<div class='metric-row'><span>Communication:</span> <span>" + parseFloat(energy.communication).toFixed(2) + "</span></div>";
                    html += "<div class='metric-row'><span>Base Energy:</span> <span>" + parseFloat(energy.base_power).toFixed(2) + "</span></div>";
                }}
                
                html += "<h4>Assigned Tasks (" + (tasks ? tasks.length : 0) + ")</h4>";
                if (tasks && tasks.length > 0) {{
                    
                    tasks.sort((a, b) => a.group - b.group);

                    for (var i = 0; i < tasks.length; i++) {{
                        let freq = tasks[i].frequency;
                        let maxLevel = Math.max(1, maxFreq - 1);
                        let ratio = Math.max(0, Math.min(1, freq / maxLevel));
                        
                        // FIXED: Using standard string concatenation to prevent Python f-string errors
                        let lightness = 95 - (ratio * 60);
                        let bgColor = "hsl(0, 100%, " + lightness + "%)";
                        let textColor = lightness < 60 ? 'white' : '#2c3e50';

                        html += "<div class='task-card' style='background-color: " + bgColor + "; border: 1px solid #ffcdd2;'>" +
                                    "<div style='color: " + textColor + "'><strong>Task ID:</strong> " + tasks[i].task + "</div>" +
                                    "<div style='color: " + textColor + "'><strong>Core Group:</strong> " + tasks[i].group + "</div>" +
                                    "<div style='color: " + textColor + "'><strong>Frequency:</strong> " + tasks[i].frequency + " / " + maxLevel + "</div>" +
                                 "</div>";
                    }}
                }} else {{
                    html += "<p><em>No tasks assigned to this node.</em></p>";
                }}
                content.innerHTML = html;
                panel.style.display = 'block';
            }} else {{
                panel.style.display = 'none';
                var updateArray = [];
                task_nodes.forEach(function(node) {{
                    updateArray.push({{id: node.id, color: {{background: '#e3f2fd', border: '#90caf9'}}}});
                }});
                task_nodes.update(updateArray);
                task_network.fit({{animation: true}});
            }}
        }});

        if(stepNames.length > 0) {{
            loadStep(stepNames[0]);
        }} else {{
            document.getElementById('step-controls').innerHTML = "<p style='color:red;'>No Step data found!</p>";
        }}
    </script>
</body>
</html>
"""

# Save to an HTML file
file_name = os.path.join(parent_folder, 'continuum_multistep_dashboard.html')
with open(file_name, 'w') as f:
    f.write(html_template)
print(f"File '{file_name}' generated successfully with sorting and frequency color coding!")