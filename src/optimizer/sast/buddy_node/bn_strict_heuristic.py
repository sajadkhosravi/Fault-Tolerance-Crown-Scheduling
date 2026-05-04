from src.optimizer.optimizer_enums import TaskStatus
from src.optimizer.optimizer import Optimizer
from src.component.architecture.node_status import Status as NodeStatus
from src.optimizer.optimizer_enums import Method, Status as OPT_STATUS
from src.optimizer.optimizer_enums import MappingLevel as PreserveMappingLevel
from queue import Queue
import pandas as pd
import time


class BuddyNodeStrictSAST(Optimizer):
    def __init__(self, task_graph, ecc, timeout, result_path, is_first_step=True,
                 method_type=Method.PRIMARY_BACKUP_TWO_STEPS):
        super().__init__(task_graph, ecc)
        self.is_first_step = is_first_step
        self.method_type = method_type
        self.workload_slack = [[] for _ in range(self.ecc.get_num_nodes())]
        self.outgoing_channel_slack = []
        self.incoming_channel_slack = []
        self.active_nodes = [0] * self.ecc.get_num_nodes()
        cloud_id = self.ecc.get_node_ids_by_layer("CLOUD")[0]
        self.active_nodes[cloud_id] = 1
        self.failed_nodes = []
        self.task_mapping = pd.DataFrame(
            columns=["task", "replica", "node", "core_group", "frequency", "is_mapped", "instance"])
        self.last_round_mapped_tasks = []
        if self.is_first_step:
            self.replicas = 2  # It's only support two replicas
        else:
            self.replicas = 1
        self.preserve_mapping_level = PreserveMappingLevel.DISABLED

    def get_node_available_outgoing_links_volume(self, node, dest_layer_idx):
        return self.outgoing_channel_slack[node][dest_layer_idx]

    def get_node_available_incoming_links_volume(self, node, src_layer_idx):
        return self.incoming_channel_slack[node][src_layer_idx]

    def get_predecessor_tasks_mapping_info(self, t_id):
        predecessors = self.task_graph.get_predecessor_tasks(t_id)
        return self.task_mapping.loc[self.task_mapping["task"].isin(predecessors)]

    def is_ready_to_map(self, t_id, predecessors_mapping_info):
        predecessors = self.task_graph.get_predecessor_tasks(t_id)
        return len(predecessors) == len(predecessors_mapping_info)

    def is_mapped(self, t_id):
        mapping_info = self.task_mapping[self.task_mapping["task"] == t_id]
        if len(mapping_info) > 0 and self.ecc.nodes[mapping_info.iloc[0]["node"]].layer == "EDGE":
            if len(mapping_info) == self.replicas:
                for i in range(self.replicas):
                    if not mapping_info.iloc[i]["is_mapped"]:
                        return False
                return True
            return False
        else:
            return len(mapping_info) > 0 and mapping_info.iloc[0]["is_mapped"]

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

    def initialize_variables(self):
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

        self.failed_nodes = self.ecc.get_nodes_by_status(NodeStatus.FAILED)
        # Initialize workload slack vector
        for layer in self.ecc.layers:
            layer_nodes = self.ecc.get_node_ids_by_layer(layer)
            for u in layer_nodes:
                if u in self.failed_nodes:
                    available_workload = 0.0
                else:
                    available_workload = self.deadline
                workload_time_array = [available_workload] * self.ecc.nodes[u].num_core_groups
                self.workload_slack[u] = workload_time_array

    def pre_map_tasks(self, last_round_results, preserve_mapping_level=PreserveMappingLevel.NODE):
        num_nodes = self.ecc.get_num_nodes()
        self.preserve_mapping_level = preserve_mapping_level

        if "workload_slack" in last_round_results:
            for u in range(num_nodes):
                if u < len(last_round_results["workload_slack"]):
                    if u not in self.failed_nodes:
                        self.incoming_channel_slack[u][0] = last_round_results["incoming_channel_slack"][u][0]
                        self.incoming_channel_slack[u][1] = last_round_results["incoming_channel_slack"][u][1]
                        self.incoming_channel_slack[u][2] = last_round_results["incoming_channel_slack"][u][2]

                        self.outgoing_channel_slack[u][0] = last_round_results["outgoing_channel_slack"][u][0]
                        self.outgoing_channel_slack[u][1] = last_round_results["outgoing_channel_slack"][u][1]
                        self.outgoing_channel_slack[u][2] = last_round_results["outgoing_channel_slack"][u][2]

                        self.active_nodes[u] = last_round_results["active_nodes"][u]

            for i in range(len(last_round_results["task_mapping"])):
                row = last_round_results["task_mapping"].iloc[i]
                t_id = row["task"]
                node = row["node"]
                core_group = row["core_group"]
                frequency = row["frequency"]
                core_groups = self.get_core_groups_sorted(self.ecc.nodes[node], self.task_graph.tasks[t_id].max_width)
                largest_core_group = core_groups[0]
                highest_frequency = len(self.ecc.nodes[node].frequencies) - 1

                if node not in self.failed_nodes:
                    if preserve_mapping_level == PreserveMappingLevel.NODE:
                        self.task_mapping.loc[len(self.task_mapping)] = [t_id, 0, node, largest_core_group,
                                                                         highest_frequency, row["is_mapped"],
                                                                         row["instance"]]
                        self.workload_slack[node][largest_core_group - 1] = self.workload_slack[node][
                                                                                largest_core_group - 1] - \
                                                                            self.ecc.nodes[node].get_task_runtime(
                                                                                largest_core_group,
                                                                                self.task_graph.tasks[t_id].workload,
                                                                                self.task_graph.tasks[t_id].max_width,
                                                                                self.task_graph.tasks[t_id].type,
                                                                                highest_frequency)

                    elif preserve_mapping_level == PreserveMappingLevel.CORE:
                        self.task_mapping.loc[len(self.task_mapping)] = [t_id, 0, node, core_group, highest_frequency,
                                                                         row["is_mapped"], row["instance"]]
                        self.workload_slack[node][core_group - 1] = self.workload_slack[node][core_group - 1] - \
                                                                    self.ecc.nodes[node].get_task_runtime(core_group,
                                                                                                          self.task_graph.tasks[
                                                                                                              t_id].workload,
                                                                                                          self.task_graph.tasks[
                                                                                                              t_id].max_width,
                                                                                                          self.task_graph.tasks[
                                                                                                              t_id].type,
                                                                                                          highest_frequency)

                    elif preserve_mapping_level == PreserveMappingLevel.DVFS:
                        self.task_mapping.loc[len(self.task_mapping)] = [t_id, 0, node, core_group, frequency,
                                                                         row["is_mapped"], row["instance"]]
                        self.workload_slack[node][core_group - 1] = self.workload_slack[node][core_group - 1] - \
                                                                    self.ecc.nodes[node].get_task_runtime(core_group,
                                                                                                          self.task_graph.tasks[
                                                                                                              t_id].workload,
                                                                                                          self.task_graph.tasks[
                                                                                                              t_id].max_width,
                                                                                                          self.task_graph.tasks[
                                                                                                              t_id].type,
                                                                                                          frequency)

                    if preserve_mapping_level != PreserveMappingLevel.DISABLED:
                        self.last_round_mapped_tasks.append(t_id)

    def is_assignable(self, node, core_group, task, predecessors_info, required_time, outgoing_channel_slack,
                      incoming_channel_slack, workload_slack):
        workload_assignment_status = True
        channel_assignment_status = True

        for i in range(len(predecessors_info)):
            if node.id == predecessors_info.iloc[i]["node"]:
                continue
            remained_outgoing_channel_volume = outgoing_channel_slack[predecessors_info.iloc[i]["node"]][
                                                   node.layer_idx] - self.task_graph.edges[
                                                   (predecessors_info.iloc[i]["task"], task.id)].weight
            remained_incoming_channel_volume = incoming_channel_slack[node.id][
                                                   self.ecc.nodes[predecessors_info.iloc[i]["node"]].layer_idx] - \
                                               self.task_graph.edges[
                                                   (predecessors_info.iloc[i]["task"], task.id)].weight

            if remained_outgoing_channel_volume < 0 or remained_incoming_channel_volume < 0:
                channel_assignment_status = False
                break
            outgoing_channel_slack[predecessors_info.iloc[i]["node"]][node.layer_idx] = remained_outgoing_channel_volume
            incoming_channel_slack[node.id][
                self.ecc.nodes[predecessors_info.iloc[i]["node"]].layer_idx] = remained_incoming_channel_volume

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

    def edge_half_deadline_assign(self, node, buddy, core_group, task, predecessors_info, frequency_level):
        temp_upload_channel_slack = self.outgoing_channel_slack.copy()
        temp_download_channel_slack = self.incoming_channel_slack.copy()
        temp_workload_slack = self.workload_slack[node.id].copy()
        temp_buddy_workload_slack = self.workload_slack[buddy.id].copy()

        required_time = node.get_task_runtime(core_group, task.workload, task.max_width, task.type, frequency_level)

        workload_status, channel_status = self.is_assignable(node, core_group, task, predecessors_info, required_time,
                                                             temp_upload_channel_slack, temp_download_channel_slack,
                                                             temp_workload_slack)
        buddy_workload_status, buddy_channel_status = self.is_assignable(buddy, core_group, task, predecessors_info,
                                                                         required_time,
                                                                         temp_upload_channel_slack,
                                                                         temp_download_channel_slack,
                                                                         temp_buddy_workload_slack)
        if workload_status and channel_status and buddy_workload_status and buddy_channel_status:
            self.workload_slack[node.id] = temp_workload_slack
            self.outgoing_channel_slack = temp_upload_channel_slack
            self.incoming_channel_slack = temp_download_channel_slack
            self.workload_slack[buddy.id] = temp_buddy_workload_slack
            return True

        return False

    def edge_half_resource_assign(self, node, buddy, core_group, task, predecessors_info, frequency_level):
        node_reserved_core_groups = node.get_reserved_core_groups_for_buddy(is_buddy=node.id < buddy.id)
        if core_group in node_reserved_core_groups:
            return False

        temp_upload_channel_slack = self.outgoing_channel_slack.copy()
        temp_download_channel_slack = self.incoming_channel_slack.copy()
        temp_workload_slack = self.workload_slack[node.id].copy()
        temp_buddy_workload_slack = self.workload_slack[buddy.id].copy()

        required_time = node.get_task_runtime(core_group, task.workload, task.max_width, task.type, frequency_level)

        workload_status, channel_status = self.is_assignable(node, core_group, task, predecessors_info, required_time,
                                                             temp_upload_channel_slack, temp_download_channel_slack,
                                                             temp_workload_slack)
        buddy_workload_status, buddy_channel_status = self.is_assignable(buddy, core_group, task, predecessors_info,
                                                                         required_time,
                                                                         temp_upload_channel_slack,
                                                                         temp_download_channel_slack,
                                                                         temp_buddy_workload_slack)
        if workload_status and channel_status and buddy_workload_status and buddy_channel_status:
            self.workload_slack[node.id] = temp_workload_slack
            self.outgoing_channel_slack = temp_upload_channel_slack
            self.incoming_channel_slack = temp_download_channel_slack
            self.workload_slack[buddy.id] = temp_buddy_workload_slack
            return True

        return False

    def assign(self, node, core_group, task, predecessors_info, frequency_level):
        if node.layer == "EDGE":
            if self.is_first_step:
                if node.buddy != -1:
                    if self.method_type == Method.PRIMARY_BACKUP_BUDDY_NODE_CORE:
                        return self.edge_half_resource_assign(node, self.ecc.nodes[node.buddy], core_group, task,
                                                              predecessors_info, frequency_level)
                    elif self.method_type == Method.PRIMARY_BACKUP_BUDDY_NODE_DEADLINE:
                        return self.edge_half_deadline_assign(node, self.ecc.nodes[node.buddy], core_group, task,
                                                              predecessors_info, frequency_level)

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

    def seeding(self):
        # Srcs and Sinks don't need backup tasks.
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
            if self.assign(current_device, core_groups[0], task, pd.DataFrame(), len(current_device.frequencies) - 1):
                self.task_mapping.loc[len(self.task_mapping)] = [task.id, 0, current_device.id, core_groups[0],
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
                self.task_mapping.loc[len(self.task_mapping)] = [task.id, 0, cloud_id, core_groups[0],
                                                                 len(cloud_node.frequencies) - 1, True,
                                                                 task.instance]
            else:
                return False

        return True

    def remove_infeasible_candidates(self, t_id, mapping_candidates, replicas_nodes, pred_nodes, pred_tasks):
        feasible_candidates = []
        successor_tasks = self.task_graph.get_successor_tasks(t_id)
        sink_successors = [t for t in successor_tasks if t in self.task_graph.sink_tasks]
        only_edge = False
        if len(sink_successors) > 0:
            only_edge = True
        for mapping_candidate_in_layer in mapping_candidates:
            for candidate in mapping_candidate_in_layer:
                candidate_layer_idx = self.ecc.nodes[candidate].layer_idx
                if (only_edge and candidate_layer_idx == 0) or (candidate in self.failed_nodes) or (
                        candidate in replicas_nodes):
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
                if candidate in replicas_nodes:
                    continue

                feasible_candidates.append(candidate)
        return feasible_candidates

    def assignment(self):
        q = Queue()

        for source_task_id in self.task_graph.source_tasks:
            q.put(source_task_id)

        while not q.empty():
            current_task_id = q.get()

            are_all_replicas_mapped = False
            while not are_all_replicas_mapped:
                if not self.is_mapped(current_task_id):
                    mapped_replicas_info = self.task_mapping[self.task_mapping["task"] == current_task_id]
                    mapped_replicas_nodes = mapped_replicas_info["node"].tolist()
                    predecessors_mapping_info = self.get_predecessor_tasks_mapping_info(current_task_id)
                    predecessors_mapped_nodes = predecessors_mapping_info["node"].tolist()
                    predecessors_mapped_tasks = predecessors_mapping_info["task"].tolist()

                    mapping_candidate_nodes = self.ecc.get_connected_nodes(predecessors_mapped_nodes)
                    feasible_candidates = self.remove_infeasible_candidates(current_task_id, mapping_candidate_nodes,
                                                                            mapped_replicas_nodes,
                                                                            predecessors_mapped_nodes,
                                                                            predecessors_mapped_tasks)
                    mapping_candidate_nodes = self.get_sorted_mapping_candidate_by_energy_and_workload(
                        feasible_candidates,
                        predecessors_mapped_nodes,
                        predecessors_mapped_tasks,
                        current_task_id)
                    is_assigned = False
                    current_task = self.task_graph.tasks[current_task_id]
                    for n_id in mapping_candidate_nodes:
                        node = self.ecc.nodes[n_id]
                        core_groups = self.get_core_groups_sorted(node, current_task.max_width)
                        for i in core_groups:
                            if self.assign(node, i, current_task, predecessors_mapping_info, len(node.frequencies) - 1):
                                self.task_mapping.loc[len(self.task_mapping)] = [current_task_id, 0, n_id, i,
                                                                                 len(node.frequencies) - 1, True,
                                                                                 current_task.instance]
                                self.task_mapping.loc[len(self.task_mapping)] = [current_task_id, 1, node.buddy, i,
                                                                                 len(node.frequencies) - 1, True,
                                                                                 current_task.instance]
                                self.active_nodes[n_id] = 1
                                is_assigned = True
                                break
                        if is_assigned:
                            break
                    if not is_assigned:
                        return False

                task_mapping_status = self.task_mapping[self.task_mapping["task"] == current_task_id]
                if self.ecc.nodes[
                    task_mapping_status[task_mapping_status["replica"] == 0].iloc[0]["node"]].layer != "EDGE" or len(
                    self.task_mapping[self.task_mapping["task"] == current_task_id]) == self.replicas:
                    are_all_replicas_mapped = True

            successor_tasks = self.task_graph.get_successor_tasks(current_task_id)
            for suc_tasks in successor_tasks:
                predecessors_mapping_info = self.get_predecessor_tasks_mapping_info(suc_tasks)
                if self.is_ready_to_map(suc_tasks, predecessors_mapping_info):
                    q.put(suc_tasks)

        return True

    def tune_mapping(self):
        for j in range(len(self.task_mapping)):
            self.task_mapping.loc[j, "node_type"] = self.ecc.nodes[self.task_mapping.iloc[j]["node"]].layer_idx
            old_mapping = self.task_mapping.iloc[j]
            current_core_group = old_mapping["core_group"]
            current_frequency = old_mapping["frequency"]
            selected_core_group = -1
            selected_frequency = -2

            node = self.ecc.nodes[old_mapping["node"]]
            t_id = self.task_graph.tasks[old_mapping["task"]]
            sorted_group_frequency_list = node.get_required_energy_on_different_groups_and_frequencies(t_id)

            if self.task_mapping.iloc[j]["task"] in self.last_round_mapped_tasks:
                if self.preserve_mapping_level == PreserveMappingLevel.CORE:
                    acceptable_groups = []
                    for ik in sorted_group_frequency_list:
                        ik_arr = ik.split("-")
                        if int(ik_arr[0]) == current_core_group:
                            acceptable_groups.append(ik)
                    sorted_group_frequency_list = acceptable_groups
                elif self.preserve_mapping_level == PreserveMappingLevel.DVFS:
                    continue

            self.unassign(node, current_core_group, t_id, current_frequency)
            for ik in sorted_group_frequency_list:
                ik_arr = ik.split("-")
                if self.assign(node, int(ik_arr[0]), t_id, pd.DataFrame(), int(ik_arr[1])):
                    selected_core_group = int(ik_arr[0])
                    selected_frequency = int(ik_arr[1])
                    break

            self.task_mapping.loc[j, "core_group"] = selected_core_group
            self.task_mapping.loc[j, "frequency"] = selected_frequency

    def optimize(self):
        start_time = time.perf_counter()
        if self.task_graph.num_tasks < 3:
            status = OPT_STATUS.INFEASIBLE
        else:
            is_feasible = self.seeding()  # OK

            if not is_feasible:
                status = OPT_STATUS.INFEASIBLE
            else:
                is_feasible = self.assignment()  # OK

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

    def get_results(self, status, opt_time, method, method_type, preserve_mapping_level):
        if status == OPT_STATUS.INFEASIBLE:
            time_df = pd.DataFrame({
                "time": [opt_time],
                "status": [status.value],
                "objective_value": [0.0],
                "deadline": [self.deadline],
                "method": [method],
                "method_type": [method_type],
                "preserve_mapping_level": [preserve_mapping_level],
            })
            return {
                "status": status,
                "opt_time_df": time_df,
                "deadline": [self.deadline],
                "method": [method],
                "method_type": [method_type],
                "preserve_mapping_level": [preserve_mapping_level],
            }

        num_nodes = self.ecc.get_num_nodes()

        mapping_df = pd.DataFrame(columns=["task", "replica", "node", "group", "frequency"])
        task_mapping_output_df = pd.DataFrame(
            columns=["node", "node_layer", "instance", "task", "task_name", "task_type", "replica", "group",
                     "frequency", "energy", "execution_time", "status"])

        node_energy_consumption = pd.DataFrame(
            columns=["node", "computation", "base_energy", "communication", "overall", "power"])

        overall_energy_consumption = pd.DataFrame(
            columns=["base_energy", "communication", "computation", "overall", "power"])

        links_mapping_df = pd.DataFrame(
            columns=["link_source", "link_target", "edge_source", "edge_source_replica", "edge_target",
                     "edge_target_replica"])

        edge_mapping_output_df = pd.DataFrame(
            columns=["src_node", "src_node_layer", "target_node", "target_node_layer", "src_task", "src_task_name",
                     "src_task_type", "src_task_replica", "target_task", "target_task_name", "target_task_type",
                     "target_task_replica"])

        base_energy_consumption = 0
        for i in range(len(self.ecc.nodes)):
            node_base_energy_consumption = self.ecc.nodes[i].get_base_power() * self.deadline * self.active_nodes[i]
            node_energy_consumption.loc[i] = [i, 0, node_base_energy_consumption, 0, node_base_energy_consumption, 0]
            base_energy_consumption += node_base_energy_consumption

        execution_energy_consumption = 0
        for i in range(self.task_graph.num_tasks):
            task_replicas_info = self.task_mapping[self.task_mapping["task"] == i]
            primary_task_info = task_replicas_info[task_replicas_info["replica"] == 0].iloc[0]
            task = self.task_graph.tasks[primary_task_info["task"]]
            task_execution_energy_consumption = self.ecc.nodes[primary_task_info["node"]].get_task_energy(
                primary_task_info["core_group"],
                task.workload,
                task.max_width,
                task.type,
                primary_task_info["frequency"]
            )

            node_energy_consumption.loc[node_energy_consumption["node"] == primary_task_info[
                "node"], "computation"] += task_execution_energy_consumption
            node_energy_consumption.loc[node_energy_consumption["node"] == primary_task_info[
                "node"], "overall"] += task_execution_energy_consumption
            execution_energy_consumption += task_execution_energy_consumption

            for r in range(len(task_replicas_info)):
                mapping_df.loc[len(mapping_df)] = [task.id,
                                                   task_replicas_info.iloc[r]["replica"],
                                                   task_replicas_info.iloc[r]["node"],
                                                   task_replicas_info.iloc[r]["core_group"],
                                                   task_replicas_info.iloc[r]["frequency"]]

                task_status = TaskStatus.ACTIVE.value if task_replicas_info.iloc[r][
                                                             "replica"] == 0 else TaskStatus.DEACTIVATED.value
                task_mapping_output_df.loc[len(task_mapping_output_df)] = [task_replicas_info.iloc[r]["node"],
                                                                           self.ecc.nodes[task_replicas_info.iloc[r][
                                                                               "node"]].layer,
                                                                           task.instance,
                                                                           task.id,
                                                                           task.name,
                                                                           task.type,
                                                                           task_replicas_info.iloc[r]["replica"],
                                                                           task_replicas_info.iloc[r]["core_group"],
                                                                           task_replicas_info.iloc[r]["frequency"],
                                                                           task_execution_energy_consumption,
                                                                           self.ecc.nodes[task_replicas_info.iloc[r][
                                                                               "node"]].get_task_runtime(
                                                                               task_replicas_info.iloc[r]["core_group"],
                                                                               task.workload,
                                                                               task.max_width,
                                                                               task.type,
                                                                               task_replicas_info.iloc[r]["frequency"],
                                                                           ),
                                                                           task_status
                                                                           ]

        communication_energy_consumption = 0

        for s, d in self.task_graph.edges:
            src_node_info = self.task_mapping[self.task_mapping["task"] == s]
            dest_node_info = self.task_mapping[self.task_mapping["task"] == d]

            for src_node_replica in range(len(src_node_info)):
                for dest_node_replica in range(len(dest_node_info)):
                    src_node_id = src_node_info.iloc[src_node_replica]["node"]
                    dest_node_id = dest_node_info.iloc[dest_node_replica]["node"]

                    src_node = self.ecc.nodes[src_node_id]
                    dest_node = self.ecc.nodes[dest_node_id]

                    src_task = self.task_graph.tasks[s]
                    dest_task = self.task_graph.tasks[d]

                    edge = self.task_graph.edges[(s, d)]

                    links_mapping_df.loc[len(links_mapping_df)] = [src_node_id, dest_node_id, s, src_node_replica, d,
                                                                   dest_node_replica]
                    edge_mapping_output_df.loc[len(edge_mapping_output_df)] = [src_node_id, src_node.layer,
                                                                               dest_node_id, dest_node.layer,
                                                                               s, src_task.name, src_task.type,
                                                                               src_node_replica,
                                                                               d, dest_task.name, dest_task.type,
                                                                               dest_node_replica]

                    if src_node_id != dest_node_id:
                        task_communication_energy_consumption = self.ecc.get_comm_energy(src_node_id, dest_node_id,
                                                                                         edge.weight)

                        node_energy_consumption.loc[
                            src_node_id, "communication"] += task_communication_energy_consumption / 2
                        node_energy_consumption.loc[src_node_id, "overall"] += task_communication_energy_consumption / 2

                        node_energy_consumption.loc[
                            dest_node_id, "communication"] += task_communication_energy_consumption / 2
                        node_energy_consumption.loc[
                            dest_node_id, "overall"] += task_communication_energy_consumption / 2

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
            "deadline": [self.deadline],
            "method": [method],
            "method_type": [method_type],
            "preserve_mapping_level": [preserve_mapping_level],
        })

        task_mapping_output_df.sort_values(by=["task"], inplace=True)
        mapping_df.sort_values(by=["task"], inplace=True)

        result = self.get_system_info()
        result.update(
            {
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
        )
        return result
