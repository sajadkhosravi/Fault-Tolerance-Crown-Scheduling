from src.optimizer.sast.strictHeuristic import StrictSAST

CLOUD_ID = 0

class RelaxedSAST(StrictSAST):
    def __init__(self, task_graph, ecc, timeout):
        super().__init__(task_graph, ecc, timeout)


    def is_assignable(self, node, core_group, task, predecessors_info, required_time, outgoing_channel_slack,
                      incoming_channel_slack, workload_slack):
        workload_assignment_status = True
        channel_assignment_status = True

        for i in range(len(predecessors_info)):
            if node.id == predecessors_info.iloc[i]["Node"]:
                continue
            remained_outgoing_channel_volume = [0.0, 0.0]
            if node.layer == "EDGE":
                remained_outgoing_channel_volume[1] = outgoing_channel_slack[predecessors_info.iloc[i]["Node"]][2] - self.task_graph.edges[(predecessors_info.iloc[i]["Task"], task.id)].weight
                remained_outgoing_channel_volume[0] = outgoing_channel_slack[predecessors_info.iloc[i]["Node"]][1] - self.task_graph.edges[(predecessors_info.iloc[i]["Task"], task.id)].weight
            else:
                remained_outgoing_channel_volume[0] = outgoing_channel_slack[predecessors_info.iloc[i]["Node"]][node.layer_idx] - self.task_graph.edges[(predecessors_info.iloc[i]["Task"], task.id)].weight

            remained_incoming_channel_volume = incoming_channel_slack[node.id][self.ecc.nodes[predecessors_info.iloc[i]["Node"]].layer_idx] - self.task_graph.edges[(predecessors_info.iloc[i]["Task"], task.id)].weight

            if (remained_outgoing_channel_volume[0] < 0 and remained_outgoing_channel_volume[1] < 0) or remained_incoming_channel_volume < 0:
                channel_assignment_status = False
                break
            if self.ecc.nodes[predecessors_info.iloc[i]["Node"]].layer == "EDGE":
                outgoing_channel_slack[predecessors_info.iloc[i]["Node"]][1] = remained_outgoing_channel_volume[0]
                outgoing_channel_slack[predecessors_info.iloc[i]["Node"]][2] = remained_outgoing_channel_volume[1]
            else:
                outgoing_channel_slack[predecessors_info.iloc[i]["Node"]][node.layer_idx] = remained_outgoing_channel_volume[0]
            incoming_channel_slack[node.id][self.ecc.nodes[predecessors_info.iloc[i]["Node"]].layer_idx] = remained_incoming_channel_volume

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