from src.optimizer.optimizer_enums import Status as OPT_STATUS
from src.optimizer.optimizer_enums import MappingLevel as PreserveMappingLevel

import math
import os
import pandas as pd


class Optimizer:

    def __init__(self, task_graph, ecc):
        self.task_graph = task_graph

        self.ecc = ecc

        self.set_U = []
        self.sets_I = []
        self.set_J = []
        self.set_R = []
        self.sets_K = []
        self.sets_M = []
        self.x_vars = {}
        self.y_vars = {}
        self.z_vars = {}

        self.deadline = 0.0

        self.replicas = 1

    def initialize_variables(self):
        pass

    def pre_map_tasks(self, last_round_results, preserve_mapping_level=PreserveMappingLevel.NODE):
        pass

    def set_deadline(self, coeff, symmetric_level=1, preset_deadline=0.0):
        cloud_custom_run_time_data = pd.read_csv("data/configs/motion_detection/task_runtimes_CLOUD.csv")
        device_custom_run_time_data = pd.read_csv("data/configs/motion_detection/task_runtimes_DEVICE.csv")
        if preset_deadline != 0:
            # Keep deadline same as other rounds.
            self.deadline = preset_deadline
            return self.deadline

        # STEP1: Calculate required time for running all tasks on all devices in device layer.
        device_cores = self.ecc.nodes_spec["DEVICE"]["cores"]
        cloud_cores = self.ecc.nodes_spec["CLOUD"]["cores"]
        total_workload = self.task_graph.get_total_workload()

        if "md_" in self.task_graph.tasks[0].type:
            lower_bound = 0
            upper_bound = 0
            for task in self.task_graph.tasks:
                upper_mask = (device_custom_run_time_data["workload"] == task.type) & (device_custom_run_time_data["active cores"] == 1)
                lower_mask = (cloud_custom_run_time_data["workload"] == task.type) & (cloud_custom_run_time_data["active cores"] == cloud_cores)
                camera_lower_mask = (device_custom_run_time_data["workload"] == task.type) & (device_custom_run_time_data["active cores"] == device_cores)
                if task.type == "md_camera":
                    lower_bound += device_custom_run_time_data.loc[upper_mask].iloc[len(self.ecc.nodes_spec["DEVICE"]["frequencies"]) - 1]["runtime (ms)"] / 1000
                    upper_bound += device_custom_run_time_data.loc[camera_lower_mask].iloc[0]["runtime (ms)"]/ 1000
                else:
                    lower_bound += cloud_custom_run_time_data.loc[lower_mask].iloc[len(self.ecc.nodes_spec["CLOUD"]["frequencies"]) - 1]["runtime (ms)"]/ 1000
                    upper_bound += device_custom_run_time_data.loc[upper_mask].iloc[0]["runtime (ms)"]/ 1000

        else:
            lower_bound = total_workload / \
                (cloud_cores * self.ecc.nodes_spec["CLOUD"]["frequencies"][-1])
            upper_bound = total_workload / \
                (1 * self.ecc.nodes_spec["DEVICE"]["frequencies"][0])

        computation_deadline = (lower_bound + upper_bound) / 2

        # STEP2: Calculate required time for communication all input data between devices and cloud.
        total_data = self.task_graph.get_total_data()
        min_bandwidth = min(self.ecc.bandwidth_device_to_edge,
                            self.ecc.bandwidth_edge_to_cloud)
        max_bandwidth = max(self.ecc.bandwidth_device_to_edge,
                            self.ecc.bandwidth_edge_to_cloud)
        min_communication_duration = total_data / (max_bandwidth / 8)
        max_communication_duration = total_data / (min_bandwidth / 8)
        communication_deadline = (
            min_communication_duration + max_communication_duration) / 2

        # STEP3: Consider max between STEP1 and STEP2 as deadline.
        self.deadline = max(computation_deadline,
                            communication_deadline) * coeff * symmetric_level

        return self.deadline

    def optimize(self):
        return {
            "status": OPT_STATUS.FEASIBLE,
            "time": 0.0
        }

    def check_required_constraint(self):
        for u, v in self.ecc.network_links:
            for s, d in self.task_graph.edges:
                for r in range(0, self.replicas):
                    for rdash in range(0, self.replicas):
                        var0 = self.y_vars[u, v, s, r, d, rdash].X
                        var1 = 0
                        var2 = 0
                        for i in self.sets_I[u]:
                            for k in self.sets_K[u]:
                                var1 += self.x_vars[s, r, u, i, k].X
                        for idash in self.sets_I[v]:
                            for kdash in self.sets_K[v]:
                                var2 += self.x_vars[s, r, v, idash, kdash].X

                        if var0 < var1 + var2 - 1:
                            return False

        return True

    def get_system_info(self):
        edges = self.task_graph.get_edges()
        edges_df = pd.DataFrame(edges, columns=["src", "dest", "weight"])
        arch_list = self.ecc.get_architecture()
        architecture_df = pd.DataFrame(
            arch_list,
            columns=["node_src", "node_src_layer",
                     "node_dest", "node_dest_layer"],
        )
        core_info_list = self.ecc.get_core_info()
        nodes_df = pd.DataFrame(
            core_info_list, columns=["node", "frequencies", "cores", "status", "crown_layers", "dvfs_islands"]
        )
        return {
            "edges_df": edges_df,
            "architecture_df": architecture_df,
            "nodes_df": nodes_df
        }

    def get_results(self, status, opt_time, method, method_type, preserve_mapping_level):
        return {}

    def print_results(self, result, output_path):
        if not os.path.exists(output_path):
            os.makedirs(output_path)
        for key in result:
            if key.endswith("_df"):
                result[key].to_csv(os.path.join(
                    output_path, key[:-3] + ".csv"), index=False)

    def get_symmetric_node_id(self, node, level):
        n_id = node.id
        if node.layer == "DEVICE":
            n_id = node.id + \
                (level * len(self.ecc.get_node_ids_by_layer("EDGE")))

        return n_id

    def get_symmetric_mirror_node_ids(self, node, level):
        devices = [
            len(self.ecc.get_node_ids_by_layer("DEVICE")),
            len(self.ecc.get_node_ids_by_layer("EDGE")),
            len(self.ecc.get_node_ids_by_layer("CLOUD")),
        ]
        n_ids = []
        if node.layer == "CLOUD":
            n_ids.append(node.id)
        elif node.layer == "EDGE":
            for l in range(1, level):
                n_ids.append(node.id + (devices[1] * l))
        else:
            for l in range(1, level):
                n_ids.append(node.id + (level * devices[1]) + (l * devices[0]))

        return n_ids

    def get_symmetrical_results(self, status, opt_time, level):
        result = self.get_results(status, opt_time)
        if result["status"] == OPT_STATUS.FEASIBLE:
            cloud_id = self.ecc.get_node_ids_by_layer("CLOUD")[0]
            cloud = self.ecc.nodes[cloud_id]
            for i in range(len(result["nodes_energy_df"])):
                row = result["nodes_energy_df"].iloc[i]
                if row["node"] == cloud_id:
                    result["nodes_energy_df"].loc[i] = [int(self.get_symmetric_node_id(cloud, level)),
                                                        row["computation"] *
                                                        level,
                                                        row["base_power"],
                                                        row["communication"] *
                                                        level,
                                                        row["computation"] * level + row["base_power"] +
                                                        row["communication"] *
                                                        level,
                                                        round(
                                                            (row["computation"] * level + row["base_power"] + row["communication"] * level) / self.deadline, 3)
                                                        ]

                else:
                    for n_id in self.get_symmetric_mirror_node_ids(self.ecc.nodes[int(row["node"])], level):
                        result["nodes_energy_df"].loc[len(result["nodes_energy_df"])] = [
                            n_id,
                            row["computation"],
                            row["base_power"],
                            row["communication"],
                            row["overall"],
                            row["power"]
                        ]
                    result["nodes_energy_df"].loc[i, "node"] = self.get_symmetric_node_id(
                        self.ecc.nodes[int(row["node"])], level)

            result["nodes_energy_df"]["node"] = result["nodes_energy_df"]["node"].astype(
                int)
            result["nodes_energy_df"].sort_values(by=["node"], inplace=True)

            overall_data = result["overall_energy_df"].iloc[0]
            result["overall_energy_df"].loc[0] = [
                overall_data["base_power"] * level -
                (level - 1) * cloud.get_base_power() * self.deadline,
                overall_data["communication"] * level,
                overall_data["computation"] * level,
                overall_data["overall"] * level -
                (level - 1) * cloud.get_base_power() * self.deadline,
                round((overall_data["overall"] * level)/self.deadline -
                      (level - 1) * cloud.get_base_power(), 3)
            ]
        return result
