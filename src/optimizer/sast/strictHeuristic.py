from src.optimizer.optimizer import Optimizer
from src.optimizer.optimizerStatus import Status as OPT_STATUS
from queue import Queue
import pandas as pd
import time


class StrictSAST(Optimizer):
    def __init__(self, task_graph, ecc, timeout):
        super().__init__(task_graph, ecc)
        self.workload_slack = [[] for _ in range(self.ecc.get_num_nodes())]
        self.outgoing_channel_slack = []
        self.incoming_channel_slack = []
        self.active_nodes = [0] * self.ecc.get_num_nodes()
        cloud_id = self.ecc.get_node_ids_by_layer("CLOUD")[0]
        self.active_nodes[cloud_id] = 1
        self.task_mapping = pd.DataFrame(columns=["Task", "Node", "Core Group", "Frequency", "IsMapped", "Instance"])
        self.last_round_mapped_tasks = []

    def get_node_available_outgoing_links_volume(self, node, dest_layer_idx):
        return self.outgoing_channel_slack[node][dest_layer_idx]

    def get_node_available_incoming_links_volume(self, node, src_layer_idx):
        return self.incoming_channel_slack[node][src_layer_idx]

    def get_predecessor_tasks_mapping_info(self, t_id):
        predecessors = self.task_graph.get_predecessor_tasks(t_id)
        return self.task_mapping.loc[self.task_mapping["Task"].isin(predecessors)]

    def is_ready_to_map(self, t_id, predecessors_mapping_info):
        predecessors = self.task_graph.get_predecessor_tasks(t_id)
        return len(predecessors) == len(predecessors_mapping_info)

    def is_mapped(self, t_id):
        mapping_info = self.task_mapping[self.task_mapping["Task"] == t_id]
        return len(mapping_info) > 0 and mapping_info.iloc[0]["IsMapped"]

    def get_core_groups_sorted(self, node, max_width):
        needed_cores = max_width
        core_groups = node.get_groups_with_specific_width(needed_cores)
        while len(core_groups) == 0:
            needed_cores /= 2
            core_groups = node.get_groups_with_specific_width(needed_cores)
        data = {}
        for group in core_groups:
            data[group] = self.workload_slack[node.id][group - 1]
        return sorted(data, key=lambda x: data[x], reverse=True)


    def initialize_variables(self, last_round_results):
        num_nodes = self.ecc.get_num_nodes()
        self.slacks_init()

        if "workload_slack" in last_round_results:
            last_round_deadline = last_round_results["deadline"]
            for u in range(num_nodes):
                if u < len(last_round_results["workload_slack"]):
                    self.incoming_channel_slack[u][0] = self.incoming_channel_slack[u][0] - self.ecc.get_node_incoming_links_volume(u, "DEVICE", last_round_deadline) + last_round_results["incoming_channel_slack"][u][0]
                    self.incoming_channel_slack[u][1] = self.incoming_channel_slack[u][1] - self.ecc.get_node_incoming_links_volume(u, "EDGE", last_round_deadline) + last_round_results["incoming_channel_slack"][u][1]
                    self.incoming_channel_slack[u][2] = self.incoming_channel_slack[u][2] - self.ecc.get_node_incoming_links_volume(u, "CLOUD", last_round_deadline) + last_round_results["incoming_channel_slack"][u][2]

                    self.outgoing_channel_slack[u][0] = self.outgoing_channel_slack[u][0] - self.ecc.get_node_outgoing_links_volume(u, "DEVICE",last_round_deadline) + last_round_results["outgoing_channel_slack"][u][0]
                    self.outgoing_channel_slack[u][1] = self.outgoing_channel_slack[u][1] - self.ecc.get_node_outgoing_links_volume(u, "EDGE",last_round_deadline) + last_round_results["outgoing_channel_slack"][u][1]
                    self.outgoing_channel_slack[u][2] = self.outgoing_channel_slack[u][2] - self.ecc.get_node_outgoing_links_volume(u, "CLOUD", last_round_deadline) + last_round_results["outgoing_channel_slack"][u][2]

                    self.active_nodes[u] = last_round_results["active_nodes"][u]

            for i in range(len(last_round_results["task_mapping"])):
                row = last_round_results["task_mapping"].iloc[i]
                self.task_mapping.loc[len(self.task_mapping)] = [row["Task"], row["Node"], row["Core Group"], len(self.ecc.nodes[row["Node"]].frequencies) - 1, row["IsMapped"], row["Instance"]]
                self.last_round_mapped_tasks.append(row["Task"])
                self.workload_slack[row["Node"]][row["Core Group"]-1] = self.workload_slack[row["Node"]][row["Core Group"]-1] - self.ecc.nodes[row["Node"]].get_task_runtime(row["Core Group"], self.task_graph.tasks[row["Task"]].workload, self.task_graph.tasks[row["Task"]].max_width, self.task_graph.tasks[row["Task"]].type, -1)


    def is_assignable(self, node, core_group, task, predecessors_info, required_time, outgoing_channel_slack,
                      incoming_channel_slack, workload_slack):
        workload_assignment_status = True
        channel_assignment_status = True

        for i in range(len(predecessors_info)):
            if node.id == predecessors_info.iloc[i]["Node"]:
                continue
            remained_outgoing_channel_volume = outgoing_channel_slack[predecessors_info.iloc[i]["Node"]][
                                                   node.layer_idx] - self.task_graph.edges[
                                                   (predecessors_info.iloc[i]["Task"], task.id)].weight
            remained_incoming_channel_volume = incoming_channel_slack[node.id][
                                                   self.ecc.nodes[predecessors_info.iloc[i]["Node"]].layer_idx] - \
                                               self.task_graph.edges[
                                                   (predecessors_info.iloc[i]["Task"], task.id)].weight

            if remained_outgoing_channel_volume < 0 or remained_incoming_channel_volume < 0:
                channel_assignment_status = False
                break
            outgoing_channel_slack[predecessors_info.iloc[i]["Node"]][node.layer_idx] = remained_outgoing_channel_volume
            incoming_channel_slack[node.id][
                self.ecc.nodes[predecessors_info.iloc[i]["Node"]].layer_idx] = remained_incoming_channel_volume

        core_groups = [core_group]
        core_groups = core_groups + node.get_parent_core_groups(core_group)
        core_groups = core_groups + node.get_child_core_groups(core_group)

        for i in core_groups:
            if workload_slack[i - 1] - required_time < 0:
                workload_assignment_status = False
                break
            else:
                workload_slack[i - 1] = workload_slack[i - 1] - required_time

        return workload_assignment_status, channel_assignment_status

    def assign(self, node, core_group, task, predecessors_info, frequency_level):
        temp_upload_channel_slack = self.outgoing_channel_slack.copy()
        temp_download_channel_slack = self.incoming_channel_slack.copy()
        temp_workload_slack = self.workload_slack[node.id].copy()

        required_time = node.get_task_runtime(core_group, task.workload, task.max_width, task.type, frequency_level)

        workload_status, channel_status = self.is_assignable(node, core_group, task, predecessors_info, required_time,
                                                             temp_upload_channel_slack, temp_download_channel_slack,
                                                             temp_workload_slack)
        if workload_status and channel_status:
            self.workload_slack[node.id] = temp_workload_slack
            self.outgoing_channel_slack = temp_upload_channel_slack
            self.incoming_channel_slack = temp_download_channel_slack
            return True

        return False

    def unassign(self, node, core_group, task, frequency_level):
        required_time = node.get_task_runtime(core_group, task.workload, task.max_width, task.type, frequency_level)

        core_groups = [core_group]
        core_groups = core_groups + node.get_parent_core_groups(core_group)
        core_groups = core_groups + node.get_child_core_groups(core_group)
        for i in core_groups:
            self.workload_slack[node.id][i - 1] = self.workload_slack[node.id][i - 1] + required_time

    def get_total_task_energy(self, src_node_ids, dest_node, src_tasks, dest_task, core_group):
        execution_energy = dest_node.get_task_runtime(core_group, dest_task.workload, dest_task.max_width,
                                                      dest_task.type, -1)

        comm_energy = 0
        for i in range(len(src_node_ids)):
            comm_energy += self.ecc.get_comm_energy(src_node_ids[i], dest_node.id,
                                                    self.task_graph.edges[(src_tasks[i], dest_task.id)].weight)

        total_energy = execution_energy + comm_energy
        if self.active_nodes[dest_node.id] == 0:
            total_energy += dest_node.get_base_power() * self.deadline

        return total_energy

    def get_sorted_mapping_candidate_by_energy_and_workload(self, available_nodes, src_node_ids, src_task_ids,
                                                            dest_task_id):
        candidates = {}
        max_energy = 0
        max_workload = 0
        dest_task = self.task_graph.tasks[dest_task_id]
        for n_id in available_nodes:
            node = self.ecc.nodes[n_id]
            core_groups = self.get_core_groups_sorted(node, self.task_graph.tasks[dest_task_id].max_width)
            candidates[n_id] = {
                "energy": self.get_total_task_energy(src_node_ids, node, src_task_ids, dest_task, core_groups[0]),
                "available_workload": self.workload_slack[n_id][core_groups[0] - 1]}
            if candidates[n_id]["energy"] > max_energy:
                max_energy = candidates[n_id]["energy"]
            if candidates[n_id]["available_workload"] > max_workload:
                max_workload = candidates[n_id]["available_workload"]

        for n_id in available_nodes:
            energy_norm = 0
            available_workload_norm = 0
            if max_energy > 0:
                energy_norm = candidates[n_id]["energy"] / max_energy
            if max_workload > 0:
                available_workload_norm = candidates[n_id]["available_workload"] / max_workload
            candidates[n_id] = energy_norm + available_workload_norm
        return sorted(candidates, key=lambda x: candidates[x])

    def slacks_init(self):
        # Initialize channel slack vector
        for u in range(self.ecc.get_num_nodes()):
            self.outgoing_channel_slack.append(
                [
                    self.ecc.get_node_outgoing_links_volume(u, "DEVICE", self.deadline),
                    self.ecc.get_node_outgoing_links_volume(u, "EDGE", self.deadline),
                    self.ecc.get_node_outgoing_links_volume(u, "CLOUD", self.deadline),
                ]
            )
            self.incoming_channel_slack.append(
                [
                    self.ecc.get_node_incoming_links_volume(u, "DEVICE", self.deadline),
                    self.ecc.get_node_incoming_links_volume(u, "EDGE", self.deadline),
                    self.ecc.get_node_incoming_links_volume(u, "CLOUD", self.deadline),
                ]
            )

        # Initialize workload slack vector
        for layer in self.ecc.layers:
            layer_nodes = self.ecc.get_node_ids_by_layer(layer)
            for u in layer_nodes:
                workload_time_array = [self.deadline] * self.ecc.nodes[u].num_core_groups
                self.workload_slack[u] = workload_time_array

    def seeding(self):
        current_device_idx = 0
        devices = self.ecc.get_node_ids_by_layer("DEVICE")
        for t_id in self.task_graph.source_tasks:
            if t_id in self.last_round_mapped_tasks:
                current_device_idx += 1
                if current_device_idx >= len(devices):
                    current_device_idx = 0
                continue
            task = self.task_graph.tasks[t_id]
            current_device = self.ecc.nodes[devices[current_device_idx]]
            core_groups = self.get_core_groups_sorted(current_device, self.task_graph.tasks[t_id].max_width)
            if self.assign(current_device, core_groups[0], task, pd.DataFrame(), -1):
                self.task_mapping.loc[len(self.task_mapping)] = [task.id, current_device.id, core_groups[0],
                                                                 len(current_device.frequencies) - 1, True,
                                                                 task.instance]
                self.active_nodes[current_device.id] = 1
                current_device_idx += 1
                if current_device_idx >= len(devices):
                    current_device_idx = 0
            else:
                return False

        cloud_id = self.ecc.get_node_ids_by_layer("CLOUD")[0]
        cloud_node = self.ecc.nodes[cloud_id]
        for t_id in self.task_graph.sink_tasks:
            if t_id in self.last_round_mapped_tasks:
                continue
            task = self.task_graph.tasks[t_id]
            core_groups = self.get_core_groups_sorted(cloud_node, task.max_width)
            if self.assign(cloud_node, core_groups[0], task, pd.DataFrame(), -1):
                self.task_mapping.loc[len(self.task_mapping)] = [task.id, cloud_id, core_groups[0],
                                                                 len(cloud_node.frequencies) - 1, True,
                                                                 task.instance]
            else:
                return False

        return True

    def remove_infeasible_candidates(self, t_id, mapping_candidates, pred_nodes, pred_tasks):
        feasible_candidates = []
        successor_tasks = self.task_graph.get_successor_tasks(t_id)
        sink_successors = [t for t in successor_tasks if t in self.task_graph.sink_tasks]
        only_edge = False
        if len(sink_successors) > 0:
            only_edge = True
        for mapping_candidate_in_layer in mapping_candidates:
            for candidate in mapping_candidate_in_layer:
                candidate_layer_idx = self.ecc.nodes[candidate].layer_idx
                if only_edge and candidate_layer_idx == 0:
                    continue
                for i in range(len(pred_nodes)):
                    if candidate == pred_nodes[i]:
                        continue
                    if self.get_node_available_outgoing_links_volume(pred_nodes[i], candidate_layer_idx) < \
                            self.task_graph.edges[
                                (pred_tasks[i], t_id)].weight:
                        break
                    if self.get_node_available_incoming_links_volume(candidate,
                                                                     self.ecc.nodes[pred_nodes[i]].layer_idx) < \
                            self.task_graph.edges[(pred_tasks[i], t_id)].weight:
                        break

                feasible_candidates.append(candidate)
        return feasible_candidates

    def assignment(self):
        q = Queue()

        for source_task_id in self.task_graph.source_tasks:
            q.put(source_task_id)

        while not q.empty():
            current_task_id = q.get()
            if current_task_id in self.last_round_mapped_tasks:
                continue
            if not self.is_mapped(current_task_id):
                predecessors_mapping_info = self.get_predecessor_tasks_mapping_info(current_task_id)
                mapped_nodes = predecessors_mapping_info["Node"].tolist()
                mapped_tasks = predecessors_mapping_info["Task"].tolist()

                mapping_candidate_nodes = self.ecc.get_connected_nodes(mapped_nodes)
                feasible_candidates = self.remove_infeasible_candidates(current_task_id, mapping_candidate_nodes,
                                                                        mapped_nodes, mapped_tasks)
                mapping_candidate_nodes = self.get_sorted_mapping_candidate_by_energy_and_workload(feasible_candidates,
                                                                                                   mapped_nodes,
                                                                                                   mapped_tasks,
                                                                                                   current_task_id)
                is_assigned = False
                current_task = self.task_graph.tasks[current_task_id]
                for n_id in mapping_candidate_nodes:
                    node = self.ecc.nodes[n_id]
                    core_groups = self.get_core_groups_sorted(node, current_task.max_width)
                    for i in core_groups:
                        if self.assign(node, i, current_task, predecessors_mapping_info, -1):
                            self.task_mapping.loc[len(self.task_mapping)] = [current_task_id, n_id, i,
                                                                             len(node.frequencies) - 1, True,
                                                                             current_task.instance]
                            self.active_nodes[n_id] = 1
                            is_assigned = True
                            break
                    if is_assigned:
                        break
                if not is_assigned:
                    return False

            successor_tasks = self.task_graph.get_successor_tasks(current_task_id)
            for suc_tasks in successor_tasks:
                predecessors_mapping_info = self.get_predecessor_tasks_mapping_info(suc_tasks)
                if self.is_ready_to_map(suc_tasks, predecessors_mapping_info):
                    q.put(suc_tasks)

        return True

    def tune_mapping(self):
        for j in range(len(self.task_mapping)):
            self.task_mapping.loc[j, "node type"] = self.ecc.nodes[self.task_mapping.iloc[j]["Node"]].layer_idx
            previous_mapping = self.task_mapping.iloc[j]
            current_core_group = previous_mapping["Core Group"]
            current_frequency = previous_mapping["Frequency"]
            selected_core_group = -1
            selected_frequency = -2

            node = self.ecc.nodes[previous_mapping["Node"]]
            task = self.task_graph.tasks[previous_mapping["Task"]]
            sorted_group_frequency_list = node.get_required_energy_on_different_groups_and_frequencies(task)

            if self.task_mapping.iloc[j]["Task"] in self.last_round_mapped_tasks:
                acceptable_groups = []
                for ik in sorted_group_frequency_list:
                    ik_arr = ik.split("-")
                    if int(ik_arr[0]) == current_core_group:
                        acceptable_groups.append(ik)
                sorted_group_frequency_list = acceptable_groups

            self.unassign(node, current_core_group, task, current_frequency)
            for ik in sorted_group_frequency_list:
                ik_arr = ik.split("-")
                if self.assign(node, int(ik_arr[0]), task, pd.DataFrame(), int(ik_arr[1])):
                    selected_core_group = int(ik_arr[0])
                    selected_frequency = int(ik_arr[1])
                    break

            self.task_mapping.loc[j, "Core Group"] = selected_core_group
            self.task_mapping.loc[j, "Frequency"] = selected_frequency

    def optimize(self):
        start_time = time.perf_counter()
        if self.task_graph.num_tasks < 3:
            status = OPT_STATUS.INFEASIBLE
        else:
            # self.slacks_init()

            is_feasible = self.seeding()

            if not is_feasible:
                status = OPT_STATUS.INFEASIBLE
            else:
                is_feasible = self.assignment()

                if not is_feasible:
                    status = OPT_STATUS.INFEASIBLE
                else:
                    self.tune_mapping()
                    status = OPT_STATUS.FEASIBLE
        end_time = time.perf_counter()
        optimization_time = end_time - start_time
        return {
            "status": status,
            "opt_time": optimization_time
        }

    def get_results(self, status, opt_time):
        if status == OPT_STATUS.INFEASIBLE:
            time_df = pd.DataFrame({
                "time": [opt_time],
                "status": [status.value],
                "objective_value": [0.0]
            })
            return {
                "status": status,
                "opt_time_df": time_df,
                "deadline": [self.deadline]
            }

        num_nodes = self.ecc.get_num_nodes()
        mapping_df = pd.DataFrame(columns=["node", "group", "task", "frequency"])
        task_mapping_output_df = pd.DataFrame(
            columns=["node", "node_layer", "instance", "task", "task_name", "task_type", "group", "frequency",
                     "energy"])

        node_energy_consumption = pd.DataFrame(
            columns=["node", "computation", "base_power", "communication", "overall", "power"])
        overall_energy_consumption = pd.DataFrame(
            columns=["base_power", "communication", "computation", "overall", "power"])
        links_mapping_df = pd.DataFrame(columns=["link_source", "link_target", "edge_source", "edge_target"])
        edge_mapping_output_df = pd.DataFrame(
            columns=["src_node", "src_node_layer", "target_node", "target_node_layer", "src_task", "src_task_name",
                     "src_task_type", "target_task", "target_task_name", "target_task_type"])

        base_energy_consumption = 0
        for i in range(len(self.ecc.nodes)):
            node_base_energy_consumption = self.ecc.nodes[i].get_base_power() * self.deadline * self.active_nodes[i]
            node_energy_consumption.loc[i] = [i, 0, node_base_energy_consumption, 0, node_base_energy_consumption, 0]
            base_energy_consumption += node_base_energy_consumption

        execution_energy_consumption = 0
        for i in range(len(self.task_mapping)):
            task = self.task_graph.tasks[self.task_mapping.iloc[i]["Task"]]
            task_execution_energy_consumption = self.ecc.nodes[self.task_mapping.iloc[i]["Node"]].get_task_energy(
                self.task_mapping.iloc[i]["Core Group"],
                task.workload,
                task.max_width,
                task.type,
                self.task_mapping.iloc[i]["Frequency"]
            )

            node_energy_consumption.loc[node_energy_consumption["node"] == self.task_mapping.iloc[i][
                "Node"], "computation"] += task_execution_energy_consumption
            node_energy_consumption.loc[node_energy_consumption["node"] == self.task_mapping.iloc[i][
                "Node"], "overall"] += task_execution_energy_consumption
            execution_energy_consumption += task_execution_energy_consumption

            mapping_df.loc[len(mapping_df)] = [self.task_mapping.iloc[i]["Node"],
                                               self.task_mapping.iloc[i]["Core Group"],
                                               task.id,
                                               self.task_mapping.iloc[i]["Frequency"]]

            task_mapping_output_df.loc[len(task_mapping_output_df)] = [self.task_mapping.iloc[i]["Node"],
                                                                       self.ecc.nodes[
                                                                           self.task_mapping.iloc[i]["Node"]].layer,
                                                                       task.instance,
                                                                       task.id,
                                                                       task.name,
                                                                       task.type,
                                                                       self.task_mapping.iloc[i]["Core Group"],
                                                                       self.task_mapping.iloc[i]["Frequency"],
                                                                       task_execution_energy_consumption]

        communication_energy_consumption = 0

        for r, s in self.task_graph.edges:
            src_node_id = self.task_mapping.loc[self.task_mapping["Task"] == r].iloc[0]["Node"]
            dest_node_id = self.task_mapping.loc[self.task_mapping["Task"] == s].iloc[0]["Node"]

            src_node = self.ecc.nodes[src_node_id]
            dest_node = self.ecc.nodes[dest_node_id]

            src_task = self.task_graph.tasks[r]
            dest_task = self.task_graph.tasks[s]

            edge = self.task_graph.edges[(r, s)]

            links_mapping_df.loc[len(links_mapping_df)] = [src_node_id, dest_node_id, r, s]
            edge_mapping_output_df.loc[len(edge_mapping_output_df)] = [src_node_id, src_node.layer,
                                                                       dest_node_id, dest_node.layer,
                                                                       r, src_task.name, src_task.type,
                                                                       s, dest_task.name, dest_task.type]

            if src_node_id != dest_node_id:
                task_communication_energy_consumption = self.ecc.get_comm_energy(src_node_id, dest_node_id, edge.weight)

                node_energy_consumption.loc[src_node_id, "communication"] += task_communication_energy_consumption / 2
                node_energy_consumption.loc[src_node_id, "overall"] += task_communication_energy_consumption / 2

                node_energy_consumption.loc[dest_node_id, "communication"] += task_communication_energy_consumption / 2
                node_energy_consumption.loc[dest_node_id, "overall"] += task_communication_energy_consumption / 2

                communication_energy_consumption += task_communication_energy_consumption

        total_energy_consumption = base_energy_consumption + execution_energy_consumption + communication_energy_consumption

        overall_energy_consumption.loc[0] = [base_energy_consumption, communication_energy_consumption,
                                             execution_energy_consumption, total_energy_consumption,
                                             round(total_energy_consumption / self.deadline, 3)]
        print(total_energy_consumption)

        for i in range(len(self.ecc.nodes)):
            node_energy_consumption.loc[i, "power"] = round(node_energy_consumption.loc[i, "overall"] / self.deadline,
                                                            3)

        active_nodes_dict = {"solution_value": self.active_nodes}
        active_nodes_df = pd.DataFrame(active_nodes_dict)

        time_df = pd.DataFrame({
            "time": [opt_time],
            "status": [status.value],
            "objective_value": [0.0],
            "deadline": [self.deadline]
        })

        task_mapping_output_df.sort_values(by=["task"], inplace=True)
        mapping_df.sort_values(by=["task"], inplace=True)

        return {
            "status": status,
            "mapping_df": mapping_df,
            "links_mapping_df": links_mapping_df,
            "nodes_energy_df": node_energy_consumption,
            "overall_energy_df": overall_energy_consumption,
            "task_mapping_output_df": task_mapping_output_df,
            "edge_mapping_output_df": edge_mapping_output_df,
            "node_status_df": active_nodes_df,
            "opt_time_df": time_df,
            "workload_slack": self.workload_slack,
            "outgoing_channel_slack": self.outgoing_channel_slack,
            "incoming_channel_slack": self.incoming_channel_slack,
            "task_mapping": self.task_mapping,
            "active_nodes": self.active_nodes,
            "deadline": self.deadline
        }
