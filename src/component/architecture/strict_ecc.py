from src.component.architecture.node import Node
from src.component.architecture.node_status import Status as NodeStatus
import pandas as pd
import csv

class StrictECC:
    def __init__(self, resources):
        # ------------ Load Nodes information ------------
        self.nodes = []
        self.layers = resources["layers"]
        self.nodes_layers_mapping = {layer: [] for layer in self.layers}
        self.nodes_spec = resources["computation_resources"]
        self.buddy_nodes = []
        # =================================================

        # ------------ Load communication links information ------------
        self.network_links = []
        # self.network_links = resources["communication_resources"]["network_links"]
        self.bandwidth_device_to_edge = resources["communication_resources"]["bandwidth_device_to_edge"]
        self.power_device_to_edge = resources["communication_resources"]["power_device_to_edge"]
        self.bandwidth_edge_to_cloud = resources["communication_resources"]["bandwidth_edge_to_cloud"]
        self.power_edge_to_cloud = resources["communication_resources"]["power_edge_to_cloud"]

        self.upload_bandwidth_device = resources["communication_resources"]["upload_bandwidth_device"]
        self.download_bandwidth_edge_device = resources["communication_resources"]["download_bandwidth_edge_device"]
        self.upload_bandwidth_edge_cloud = resources["communication_resources"]["upload_bandwidth_edge_cloud"]
        self.download_bandwidth_cloud = resources["communication_resources"]["download_bandwidth_cloud"]
        # =================================================

        custom_data_path = "data/configs/motion_detection/"

        motion_detection_task_types = ['md_camera', 'md_combine', 'md_displacement', 'md_greyscale', 'md_mean', 'md_sobelh', 'md_sobelv', 'md_spatial', 'md_temporal', 'md_write']

        self.custom_run_time_data = {
            "DEVICE": {},
            "EDGE": {},
            "CLOUD": {},
        }
        self.custom_energy_data = {
            "DEVICE": {},
            "EDGE": {},
            "CLOUD": {},
        }

        for layer in ["DEVICE", "EDGE", "CLOUD"]:
            dict = {}
            FREQ_INDEX = {f: i for i, f in enumerate(self.nodes_spec[layer]["frequencies"])}
            with open(f'{custom_data_path}task_runtimes_{layer}.csv', newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if float(row["frequency(GHz)"]) not in FREQ_INDEX:
                        continue
                    # Some CSVs use floats like '1.0' for integer fields; parse safely
                    key = (
                        row["task_type"].strip(),
                        int(row["active_cores"]),
                        FREQ_INDEX[float(row["frequency(GHz)"])],
                    )
                    # runtime may be a float string, convert to float before scaling to seconds
                    dict[key] = float(row["runtime (ms)"]) / 1000

            self.custom_run_time_data[layer] = dict

            dict = {}
            with open(f'{custom_data_path}powers_approx_{layer}.csv', newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if float(row["frequency(GHz)"]) not in FREQ_INDEX:
                        continue
                    key = (
                        row["task_type"].strip(),
                        FREQ_INDEX[float(row["frequency(GHz)"])],
                    )
                    # store as float for numeric computations
                    dict[key] = float(row["per_core_power(W)"])

            self.custom_energy_data[layer] = dict

    def add_multiple_nodes(self, nodes, symmetric_level=1):
        n_id = len(self.nodes)
        for node_layer in nodes:
            if nodes[node_layer]["type"] == "ADD":
                for i in range(nodes[node_layer]["count"]):
                    self.nodes.append(Node(n_id, node_layer + str(i), node_layer, self.layers.index(node_layer), self.nodes_spec[node_layer], symmetric_level, self.custom_run_time_data[node_layer], self.custom_energy_data[node_layer]))
                    self.nodes_layers_mapping[node_layer].append(n_id)
                    n_id += 1
                if "frequency" in nodes[node_layer] and len(nodes[node_layer]["frequency"]) > 0:
                    for node_id in self.nodes_layers_mapping[node_layer]:
                        self.nodes[node_id].frequencies = self.nodes[node_id].frequencies + nodes[node_layer]["frequency"]
                        for op in nodes[node_layer]["powers"]:
                            self.nodes[node_id].powers[op] = self.nodes[node_id].powers[op] + nodes[node_layer]["powers"][op]

    def add_multiple_links(self, links):
        layer_identifiers = {
            "D": "DEVICE",
            "E": "EDGE",
            "C": "CLOUD"
        }
        for src, dest in links:
            src_id = self.nodes_layers_mapping[layer_identifiers[src[0]]][int(src[1:])]
            dest_id = self.nodes_layers_mapping[layer_identifiers[dest[0]]][int(dest[1:])]
            self.network_links.append((src_id, dest_id))

    def add_buddy_nodes(self, buddy_nodes):
        layer_identifiers = {
            "D": "DEVICE",
            "E": "EDGE",
            "C": "CLOUD"
        }
        for buddy1, buddy2 in buddy_nodes:
            node_id_1 = self.get_node_id(layer_identifiers[buddy1[0]], int(buddy1[1:]))
            node_id_2 = self.get_node_id(layer_identifiers[buddy2[0]], int(buddy2[1:]))
            self.buddy_nodes.append((node_id_1, node_id_2))
            self.nodes[node_id_1].buddy = node_id_2
            self.nodes[node_id_2].buddy = node_id_1
    def add_node(self, layer, node):
        node.id = len(self.nodes)
        node.layer = layer
        node.layer_idx = self.layers.index(layer)
        self.nodes.append(node)
        self.nodes_layers_mapping[layer].append(node.id)

    def get_node_id(self, layer, n_id):
        node_id = self.nodes_layers_mapping[layer][int(n_id)]
        return node_id

    def add_link(self, src_node, dest_node):
        self.network_links.append((src_node, dest_node))

    def get_num_nodes(self):
        return len(self.nodes)

    def get_node_ids_by_layer(self, layer):
        return self.nodes_layers_mapping[layer]

    def get_node_layer_index(self, n_id):
        return self.layers.index(self.nodes[n_id].layer)

    def get_node_outgoing_links_volume(self, node, dest_type, deadline):
        # Link exists, determine type of nodes
        if self.nodes[node].layer == "DEVICE" and dest_type == "EDGE":
            # Volume depends on bandwidth and round length
            # Bandwidth is in MBit/s, deadline in s, volume in MB
            return (self.upload_bandwidth_device / 8) * deadline
        if self.nodes[node].layer == "EDGE" and dest_type == "CLOUD":
            return (self.upload_bandwidth_edge_cloud / 8) * deadline
        return 0.0

    def get_node_incoming_links_volume(self, node, src_type, deadline):
        if self.nodes[node].layer == "EDGE" and src_type == "DEVICE":
            # Volume depends on bandwidth and round length
            # Bandwidth is in MBit/s, deadline in s, volume in MB
            return (self.download_bandwidth_edge_device / 8) * deadline
        if self.nodes[node].layer == "CLOUD" and src_type == "EDGE":
            return (self.download_bandwidth_cloud / 8) * deadline
        return 0.0

    def get_comm_energy(self, orig_node, dest_node, data_amount):
        # data to transfer is given in MB
        # Bandwidth is in MBit/s, power in W
        if orig_node == dest_node:
            return 0.0
        elif self.nodes[orig_node].layer == "DEVICE" and self.nodes[dest_node].layer == "EDGE":
            bandwidth = self.bandwidth_device_to_edge
            power = self.power_device_to_edge
        elif self.nodes[orig_node].layer == "EDGE" and self.nodes[dest_node].layer == "CLOUD":
            bandwidth = self.bandwidth_edge_to_cloud
            power = self.power_edge_to_cloud
        else:
            raise ValueError("Implausible node pair discovered in bandwidth request.")
        comm_duration = data_amount / (bandwidth / 8)
        # Communication energy is in J
        return comm_duration * power

    def get_connected_dest_nodes(self, n_id_list):
        connected_nodes = [[], [], []]
        connected_nodes_dict = {}

        for n_id in n_id_list:
            connected_nodes_dict[n_id] = set()
            connected_nodes_dict[n_id].add(n_id)

        for u, v in self.network_links:
            if u in n_id_list:
                if self.nodes[u].layer_idx <= self.nodes[v].layer_idx:
                    connected_nodes_dict[u].add(v)

        common_nodes = set.intersection(*connected_nodes_dict.values()) if connected_nodes_dict else set()

        common_nodes_arr = list(common_nodes)
        for n in common_nodes_arr:
            connected_nodes[self.nodes[n].layer_idx].append(n)

        return connected_nodes

    def get_connected_src_nodes(self, n_id_list):
        connected_nodes = [[], [], []]
        connected_nodes_dict = {}

        for n_id in n_id_list:
            connected_nodes_dict[n_id] = set()
            connected_nodes_dict[n_id].add(n_id)

        for u, v in self.network_links:
            if v in n_id_list:
                if self.nodes[u].layer_idx <= self.nodes[v].layer_idx:
                    connected_nodes_dict[v].add(u)

        common_nodes = set.intersection(*connected_nodes_dict.values()) if connected_nodes_dict else set()

        common_nodes_arr = list(common_nodes)
        for n in common_nodes_arr:
            connected_nodes[self.nodes[n].layer_idx].append(n)

        return connected_nodes

    def get_architecture(self):
        arch_list = []
        for link in self.network_links:
            src_node = self.nodes[link[0]]
            dest_node = self.nodes[link[1]]
            arch_list.append((src_node.id, src_node.layer, dest_node.id, dest_node.layer))
        return arch_list

    def get_core_info(self):
        frequency_levels = []
        for node in self.nodes:
            crown_layers = ",".join(str(layer)for layer in node.crown_layers)
            dvfs_islands_str = "|".join(",".join(str(m) for m in dvfs_island) for dvfs_island in node.dvfs_islands)
            frequency_levels.append((node.id, len(node.frequencies), node.cores, node.status.value, crown_layers, dvfs_islands_str))
        return frequency_levels

    def get_nodes_by_status(self, status):
        return [node.id for node in self.nodes if node.status == status]

    def reset_nodes_status(self):
        for node in self.nodes:
            node.status = NodeStatus.ON