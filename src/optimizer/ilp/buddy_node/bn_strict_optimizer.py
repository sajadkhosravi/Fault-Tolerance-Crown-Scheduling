from src.optimizer.optimizer import Optimizer
from src.optimizer.optimizer_enums import Status as OPT_STATUS
from src.optimizer.optimizer_enums import TaskStatus
from src.component.architecture.node_status import Status as NodeStatus
from src.optimizer.optimizer_enums import MappingLevel as PreserveMappingLevel
from src.optimizer.optimizer import Optimizer
from src.optimizer.optimizer_enums import Method
import gurobipy as grb
import pandas as pd
import time
import logging
import os


class BuddyNodeStrictOptimizer(Optimizer):

    def __init__(self, task_graph, ecc, timeout, result_path, is_first_step=True,
                 method_type=Method.PRIMARY_BACKUP_BUDDY_NODE_DEADLINE):
        super().__init__(task_graph, ecc)
        self.is_first_step = is_first_step
        self.method_type = method_type
        # ---------------- Load Optimizer -----------------
        self.opt_model = grb.Model(name="MIP Model")
        self.opt_model.setParam("TimeLimit", timeout)
        if not os.path.exists(result_path):
            os.makedirs(result_path)
        log_path = os.path.join(result_path, "gurobi.log")
        self.opt_model.setParam("LogFile", log_path)
        logging.getLogger("gurobipy").setLevel(logging.CRITICAL)
        # =================================================

    def initialize_variables(self):
        num_nodes = self.ecc.get_num_nodes()
        self.set_U = range(0, num_nodes)
        self.sets_I = []
        self.sets_I = [range(1, node.num_core_groups + 1)
                       for node in self.ecc.nodes]
        self.set_J = range(0, self.task_graph.num_tasks)
        if self.is_first_step:
            self.replicas = 2  # It's only support two replicas
        else:
            self.replicas = 1
        self.set_R = [self.replicas for _ in range(
            0, self.task_graph.num_tasks)]
        self.sets_K = [range(0, len(node.frequencies))
                       for node in self.ecc.nodes]
        self.sets_M = [range(1, node.cores + 1) for node in self.ecc.nodes]

        failed_nodes = self.ecc.get_nodes_by_status(NodeStatus.FAILED)

        # x_{j,r,u,i,k} = 1 iff replica r of task j runs in subgroup i of node u=(l,d) on frequency level k
        self.x_vars = {
            (j, r, u, i, k): self.opt_model.addVar(
                vtype=grb.GRB.BINARY, name="x_{0}_{1}_{2}_{3}_{4}".format(
                    j, r, u, i, k)
            )
            for j in self.set_J
            for r in range(self.set_R[j])
            for u in self.set_U
            for i in self.sets_I[u]
            for k in self.sets_K[u]
        }

        # y_{u,v,s,r,d,r'} = 1 iff task graph edge ((s,r),(d,r')) is mapped to network link (u,v)
        self.y_vars = {
            (u, v, s, r, d, rdash): self.opt_model.addVar(
                vtype=grb.GRB.BINARY,
                name="y_{0}_{1}_{2}_{3}_{4}_{5}".format(u, v, s, r, d, rdash),
            )
            for u in self.set_U
            for v in self.set_U
            for s, d in self.task_graph.edges
            for r in range(self.set_R[s])
            for rdash in range(self.set_R[d])
        }

        # z_u = 1 iff node u must be active, i.e. if at least one task is mapped to node u
        self.z_vars = {
            (u): self.opt_model.addVar(
                vtype=grb.GRB.BINARY, name="z_{0}".format(u))
            for u in self.set_U
        }

        for node_id in failed_nodes:
            for i in self.sets_I[node_id]:
                for j in self.set_J:
                    for r in range(self.set_R[j]):
                        for k in self.sets_K[node_id]:
                            self.x_vars[j, r, node_id, i, k].setAttr(
                                grb.GRB.Attr.LB, 0.0
                            )
                            self.x_vars[j, r, node_id, i, k].setAttr(
                                grb.GRB.Attr.UB, 0.0
                            )
            self.z_vars[node_id].setAttr(grb.GRB.Attr.LB, 0.0)
            self.z_vars[node_id].setAttr(grb.GRB.Attr.UB, 0.0)

    def pre_map_tasks(
            self, last_round_results, preserve_mapping_level=PreserveMappingLevel.NODE
    ):

        failed_nodes = self.ecc.get_nodes_by_status(NodeStatus.FAILED)
        x_val_df = last_round_results["mapping_df"]
        y_val_df = last_round_results["links_mapping_df"]
        z_val_df = last_round_results["node_status_df"]
        self.previous_node_mapping = {}
        for x_val_df_row in x_val_df.iterrows():
            row = x_val_df_row[1]
            if int(row["solution_value"]) == 1:
                if int(row["node"]) in failed_nodes:
                    continue
                if int(row["replica"]) != 0:
                    continue
                self.previous_node_mapping[(int(row["task"]), int(row["replica"]))] = (
                    int(row["node"])
                )
                if preserve_mapping_level == PreserveMappingLevel.NODE:
                    self.opt_model.addConstr(
                        grb.quicksum(
                            self.x_vars[
                                int(row["task"]),
                                int(row["replica"]),
                                int(row["node"]),
                                i,
                                k,
                            ]
                            for i in self.sets_I[int(row["node"])]
                            for k in self.sets_K[int(row["node"])]
                        )
                        == 1,
                        name="constraint_premapped_task_{0}_replica_{1}_on_{2}".format(
                            int(row["task"]), int(row["replica"]), int(row["node"])
                        ),
                    )
                elif preserve_mapping_level == PreserveMappingLevel.CORE:
                    self.opt_model.addConstr(
                        grb.quicksum(
                            self.x_vars[
                                int(row["task"]),
                                int(row["replica"]),
                                int(row["node"]),
                                int(row["group"]),
                                k,
                            ]
                            for k in self.sets_K[int(row["node"])]
                        )
                        == 1,
                        name="constraint_premapped_task_{0}_replica_{1}_on_{2}_core_group_{3}".format(
                            int(row["task"]),
                            int(row["replica"]),
                            int(row["node"]),
                            int(row["group"]),
                        ),
                    )
                elif preserve_mapping_level == PreserveMappingLevel.DVFS:
                    self.x_vars[
                        int(row["task"]),
                        int(row["replica"]),
                        int(row["node"]),
                        int(row["group"]),
                        int(row["frequency"]),
                    ].setAttr(grb.GRB.Attr.LB, 1.0)
                    self.x_vars[
                        int(row["task"]),
                        int(row["replica"]),
                        int(row["node"]),
                        int(row["group"]),
                        int(row["frequency"]),
                    ].setAttr(grb.GRB.Attr.UB, 1.0)

        for y_val_df_row in y_val_df.iterrows():
            row = y_val_df_row[1]
            if int(row["solution_value"]) == 1:
                if int(row["link_source"]) in failed_nodes or int(row["link_target"]) in failed_nodes:
                    continue
                if int(row["edge_source_replica"]) != 0 or int(row["edge_target_replica"]) != 0:
                    continue

                self.y_vars[
                    int(row["link_source"]),
                    int(row["link_target"]),
                    int(row["edge_source"]),
                    int(row["edge_source_replica"]),
                    int(row["edge_target"]),
                    int(row["edge_target_replica"]),
                ].setAttr(grb.GRB.Attr.LB, 1.0)
                self.y_vars[
                    int(row["link_source"]),
                    int(row["link_target"]),
                    int(row["edge_source"]),
                    int(row["edge_source_replica"]),
                    int(row["edge_target"]),
                    int(row["edge_target_replica"]),
                ].setAttr(grb.GRB.Attr.UB, 1.0)

        for node_idx in range(len(z_val_df)):
            if int(z_val_df.loc[node_idx]["solution_value"]) == 1:
                if node_idx in failed_nodes:
                    continue
                self.z_vars[node_idx].setAttr(grb.GRB.Attr.LB, 1.0)
                self.z_vars[node_idx].setAttr(grb.GRB.Attr.UB, 1.0)

    def set_src_sink_constraints(self):
        current_device_idx = 0
        devices = self.ecc.get_node_ids_by_layer("DEVICE")
        for source_task in self.task_graph.source_tasks:
            current_device = devices[current_device_idx]

            # For src tasks anad sink tasks, we map only the primary replica (r=0).
            self.opt_model.addConstr(
                grb.quicksum(
                    self.x_vars[source_task, 0, current_device, i, k]
                    for i in self.sets_I[current_device]
                    for k in self.sets_K[current_device]
                )
                == 1,
                name="constraint_source_task_premapped_{0}".format(source_task),
            )
            current_device_idx += 1
            if current_device_idx >= len(devices):
                current_device_idx = 0

        cloud_id = self.ecc.get_node_ids_by_layer("CLOUD")[0]
        # Map all sink tasks to cloud, we map only the primary replica (r=0).
        for sink_task in self.task_graph.sink_tasks:
            self.opt_model.addConstr(
                grb.quicksum(
                    self.x_vars[sink_task, 0, cloud_id, i, k]
                    for i in self.sets_I[cloud_id]
                    for k in self.sets_K[cloud_id]
                )
                == 1,
                name="constraint_sink_task_premapped_{0}".format(sink_task),
            )

    def set_task_mapping_constraints(self):
        # Constraint: map each task to exactly one node, core group, and frequency level
        for j in self.set_J:
            self.opt_model.addConstr(
                grb.quicksum(
                    self.x_vars[j, 0, u, i, k]
                    for u in self.set_U
                    for i in self.sets_I[u]
                    for k in self.sets_K[u]
                )
                == 1,
                name="constraint_mapped_once_{0}_{1}".format(j, 0),
            )

        # Constraint: sum of task runtimes per core must not exceed deadline
        for u in self.set_U:
            for m in self.sets_M[u]:
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.x_vars[j, 0, u, i, k]
                        * self.ecc.nodes[u].get_task_runtime(
                            i,
                            self.task_graph.tasks[j].workload,
                            self.task_graph.tasks[j].max_width,
                            self.task_graph.tasks[j].type,
                            k,
                        )
                        for i in self.ecc.nodes[u].get_groups(m)
                        for j in self.set_J
                        for k in self.sets_K[u]
                    )
                    <= self.deadline,
                    name="constraint_deadline_{0}_{1}".format(u, m),
                )

        # Constraint: sum of task runtimes per core must not exceed deadline
        if self.is_first_step and self.method_type == Method.PRIMARY_BACKUP_BUDDY_NODE_DEADLINE:
            visited_nodes = []
            for u in self.set_U:
                if self.ecc.nodes[u].layer == "EDGE":
                    buddy_id = self.ecc.nodes[u].buddy
                    if buddy_id != -1 and buddy_id in visited_nodes:
                        continue
                    else:
                        visited_nodes.append(u)
                        visited_nodes.append(buddy_id)
                    if buddy_id != -1:
                        for m in self.sets_M[u]:
                            self.opt_model.addConstr(
                                grb.quicksum(
                                    self.x_vars[j, 0, u, i, k]
                                    * self.ecc.nodes[u].get_task_runtime(
                                        i,
                                        self.task_graph.tasks[j].workload,
                                        self.task_graph.tasks[j].max_width,
                                        self.task_graph.tasks[j].type,
                                        k,
                                    )
                                    for i in self.ecc.nodes[u].get_groups(m)
                                    for j in self.set_J
                                    for k in self.sets_K[u]
                                ) +
                                grb.quicksum(
                                    self.x_vars[j, 0, buddy_id, i, k]
                                    * self.ecc.nodes[buddy_id].get_task_runtime(
                                        i,
                                        self.task_graph.tasks[j].workload,
                                        self.task_graph.tasks[j].max_width,
                                        self.task_graph.tasks[j].type,
                                        k,
                                    )
                                    for i in self.ecc.nodes[buddy_id].get_groups(m)
                                    for j in self.set_J
                                    for k in self.sets_K[buddy_id]
                                )
                                <= self.deadline,
                                name="constraint_deadline_{0}_and_{1}_{2}".format(
                                    u, buddy_id, m),
                            )

                            for j in self.set_J:
                                for i in self.sets_I[u]:
                                    for k in self.sets_K[u]:
                                        self.opt_model.addConstr(
                                            self.x_vars[j, 0, buddy_id, i, k] == self.x_vars[j, 1, u, i, k]
                                        )
                                        self.opt_model.addConstr(
                                            self.x_vars[j, 0, u, i, k] == self.x_vars[j, 1, buddy_id, i, k]
                                        )
                        continue

                for m in self.sets_M[u]:
                    self.opt_model.addConstr(
                        grb.quicksum(
                            self.x_vars[j, 0, u, i, k]
                            * self.ecc.nodes[u].get_task_runtime(
                                i,
                                self.task_graph.tasks[j].workload,
                                self.task_graph.tasks[j].max_width,
                                self.task_graph.tasks[j].type,
                                k,
                            )
                            for i in self.ecc.nodes[u].get_groups(m)
                            for j in self.set_J
                            for k in self.sets_K[u]
                        )
                        <= self.deadline,
                        name="constraint_deadline_{0}_{1}".format(u, m),
                    )

        elif self.is_first_step and self.method_type == Method.PRIMARY_BACKUP_BUDDY_NODE_CORE:
            visited_nodes = []
            for u in self.set_U:
                if self.ecc.nodes[u].layer == "EDGE":
                    buddy_id = self.ecc.nodes[u].buddy
                    if buddy_id == -1:
                        continue
                    elif buddy_id != -1 and buddy_id in visited_nodes:
                        continue
                    else:
                        visited_nodes.append(u)
                        visited_nodes.append(buddy_id)
                    if buddy_id != -1:
                        for m in self.sets_M[u]:
                            if m > self.ecc.nodes[u].cores / 2:
                                self.opt_model.addConstr(
                                    grb.quicksum(
                                        self.x_vars[j, 0, u, i, k]
                                        for i in self.ecc.nodes[u].get_groups(m)
                                        for j in self.set_J
                                        for k in self.sets_K[u]
                                    )
                                    == 0,
                                    name="constraint_deadline_{0}_{1}".format(u, m),
                                )
                                self.opt_model.addConstr(
                                    grb.quicksum(
                                        self.x_vars[j, 0, buddy_id, i, k]
                                        for i in self.ecc.nodes[buddy_id].get_groups(m)
                                        for j in self.set_J
                                        for k in self.sets_K[buddy_id]
                                    )
                                    <= self.deadline,
                                    name="constraint_deadline_{0}_{1}".format(u, m),
                                )
                                for j in self.set_J:
                                    for i in self.sets_I[buddy_id]:
                                        for k in self.sets_K[buddy_id]:
                                            self.opt_model.addConstr(
                                                self.x_vars[j, 0, buddy_id, i, k] == self.x_vars[j, 1, u, i, k],
                                                name="constraint_backup_core_group_mapping_{0}_{1}".format(buddy_id, u)
                                            )
                            if m <= self.ecc.nodes[buddy_id].cores / 2:
                                self.opt_model.addConstr(
                                    grb.quicksum(
                                        self.x_vars[j, 0, u, i, k]
                                        for i in self.ecc.nodes[u].get_groups(m)
                                        for j in self.set_J
                                        for k in self.sets_K[u]
                                    )
                                    <= self.deadline,
                                    name="constraint_deadline_{0}_{1}".format(u, m),
                                )
                                self.opt_model.addConstr(
                                    grb.quicksum(
                                        self.x_vars[j, 0, buddy_id, i, k]
                                        for i in self.ecc.nodes[buddy_id].get_groups(m)
                                        for j in self.set_J
                                        for k in self.sets_K[buddy_id]
                                    )
                                    == 0,
                                    name="constraint_deadline_{0}_{1}".format(u, m),
                                )
                                for j in self.set_J:
                                    for i in self.sets_I[u]:
                                        for k in self.sets_K[u]:
                                            self.opt_model.addConstr(
                                                self.x_vars[j, 0, u, i, k] == self.x_vars[j, 1, buddy_id, i, k],
                                                name="constraint_backup_core_group_mapping_{0}_{1}".format(u, buddy_id)
                                            )

        else:
            for u in self.set_U:
                for m in self.sets_M[u]:
                    self.opt_model.addConstr(
                        grb.quicksum(
                            self.x_vars[j, 0, u, i, k]
                            * self.ecc.nodes[u].get_task_runtime(
                                i,
                                self.task_graph.tasks[j].workload,
                                self.task_graph.tasks[j].max_width,
                                self.task_graph.tasks[j].type,
                                k,
                            )
                            for i in self.ecc.nodes[u].get_groups(m)
                            for j in self.set_J
                            for k in self.sets_K[u]
                        )
                        <= self.deadline,
                        name="constraint_deadline_{0}_{1}".format(u, m),
                    )

        # Constraint: node u must be active iff at least one task is mapped to it
        for u in self.set_U:
            for i in self.sets_I[u]:
                for j in self.set_J:
                    for r in range(self.set_R[j]):
                        if self.task_graph.tasks[j].workload > 0:
                            for k in self.sets_K[u]:
                                self.opt_model.addConstr(
                                    self.z_vars[u] >= self.x_vars[j,
                                    r, u, i, k],
                                    name="constraint_active_one_{0}_{1}_{2}_{3}_{4}".format(
                                        j, r, u, i, k
                                    ),
                                )
            self.opt_model.addConstr(
                self.z_vars[u]
                <= grb.quicksum(
                    self.x_vars[j, r, u, i, k]
                    for i in self.sets_I[u]
                    for j in self.set_J
                    for r in range(self.set_R[j])
                    for k in self.sets_K[u]
                    if self.task_graph.tasks[j].workload > 0
                ),
                name="constraint_active_zero_{0}".format(u),
            )

    def set_network_constraints(self):
        # Constraint: force y_{u,v,s,r,d,r'} to 1 if task graph edge ((s,r),(d,r')) is mapped to network link (u,v)
        for u, v in self.ecc.network_links:
            for s, d in self.task_graph.edges:
                for r in range(self.set_R[s]):
                    for rdash in range(self.set_R[d]):
                        self.opt_model.addConstr(
                            self.y_vars[u, v, s, r, d, rdash]
                            >= grb.quicksum(
                                self.x_vars[s, r, u, i, k]
                                for i in self.sets_I[u]
                                for k in self.sets_K[u]
                            )
                            + grb.quicksum(
                                self.x_vars[d, rdash, v, idash, kdash]
                                for idash in self.sets_I[v]
                                for kdash in self.sets_K[v]
                            )
                            - 1,
                            name="constraint_edges_mapped_one_{0}_{1}_{2}_{3}_{4}_{5}".format(
                                u, v, s, r, d, rdash
                            ),
                        )

        # Constraint: every task graph edge must be mapped to network link or to node-local shared memory
        for s, d in self.task_graph.edges:
            for r in range(self.set_R[s]):
                for rdash in range(self.set_R[d]):
                    self.opt_model.addConstr(
                        grb.quicksum(
                            self.y_vars[u, v, s, r, d, rdash]
                            for u, v in self.ecc.network_links
                        )
                        + grb.quicksum(
                            self.y_vars[u, u, s, r, d, rdash] for u in self.set_U
                        )
                        == 1,
                        name="constraint_all_edges_mapped_{0}_{1}_{2}_{3}".format(
                            s, r, d, rdash
                        ),
                    )

        # Constraint: no backwards data flow
        for u in self.set_U:
            for v in self.set_U:
                if (
                        u != v
                        and self.ecc.nodes[u].layer_idx >= self.ecc.nodes[v].layer_idx
                ):
                    self.opt_model.addConstr(
                        grb.quicksum(
                            self.y_vars[u, v, s, r, d, rdash]
                            for s, d in self.task_graph.edges
                            for r in range(self.set_R[s])
                            for rdash in range(self.set_R[d])
                        )
                        == 0,
                        name="constraint_backwards_dataflow_{0}_{1}".format(
                            u, v),
                    )

        for u in self.set_U:
            if self.ecc.nodes[u].layer == "DEVICE":
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[u, v, s, r, d, rdash]
                        * self.task_graph.edges[(s, d)].weight
                        for v in self.set_U
                        for s, d in self.task_graph.edges
                        for r in range(self.set_R[s])
                        for rdash in range(self.set_R[d])
                        if self.ecc.nodes[v].layer == "EDGE"
                        and (u, v) in self.ecc.network_links
                    )
                    <= self.ecc.get_node_outgoing_links_volume(
                        u, "EDGE", self.deadline
                    ),
                    name="constraint_upload_bandwidth_device_{0}".format(u),
                )

            elif self.ecc.nodes[u].layer == "EDGE":
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[v, u, s, r, d, rdash]
                        * self.task_graph.edges[(s, d)].weight
                        for s, d in self.task_graph.edges
                        for r in range(self.set_R[s])
                        for rdash in range(self.set_R[d])
                        for v in self.set_U
                        if self.ecc.nodes[v].layer == "DEVICE"
                        and (v, u) in self.ecc.network_links
                    )
                    <= self.ecc.get_node_incoming_links_volume(
                        u, "DEVICE", self.deadline
                    ),
                    name="constraint_download_bandwidth_edge_{0}_from_device".format(
                        u),
                )
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[u, v, s, r, d, rdash]
                        * self.task_graph.edges[(s, d)].weight
                        for s, d in self.task_graph.edges
                        for r in range(self.set_R[s])
                        for rdash in range(self.set_R[d])
                        for v in self.set_U
                        if self.ecc.nodes[v].layer == "CLOUD"
                        and (u, v) in self.ecc.network_links
                    )
                    <= self.ecc.get_node_outgoing_links_volume(
                        u, "CLOUD", self.deadline
                    ),
                    name="constraint_upload_bandwidth_edge_{0}_to_cloud".format(
                        u),
                )

            elif self.ecc.nodes[u].layer == "CLOUD":
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[v, u, s, r, d, rdash]
                        * self.task_graph.edges[(s, d)].weight
                        for v in self.set_U
                        for s, d in self.task_graph.edges
                        for r in range(self.set_R[s])
                        for rdash in range(self.set_R[d])
                        if self.ecc.nodes[v].layer == "EDGE"
                        and (v, u) in self.ecc.network_links
                    )
                    <= self.ecc.get_node_incoming_links_volume(
                        u, "EDGE", self.deadline
                    ),
                    name="constraint_download_bandwidth_cloud_{0}".format(u),
                )

        for s, d in self.task_graph.edges:
            for r in range(self.set_R[s]):
                for rdash in range(self.set_R[d]):
                    for u in self.set_U:
                        for v in self.set_U:
                            if (u, v) not in self.ecc.network_links and u != v:
                                self.opt_model.addConstr(
                                    grb.quicksum(
                                        self.x_vars[s, r, u, i, k]
                                        for i in self.sets_I[u]
                                        for k in self.sets_K[u]
                                    )
                                    + grb.quicksum(
                                        self.x_vars[d, rdash, v, idash, kdash]
                                        for idash in self.sets_I[v]
                                        for kdash in self.sets_K[v]
                                    )
                                    <= 1,
                                    name="constraint_no_edge_mapping_without_link_{0}_{1}_{2}_{3}_{4}_{5}".format(
                                        u, v, s, r, d, rdash
                                    ),
                                )
                        self.opt_model.addConstr(
                            grb.quicksum(
                                self.x_vars[s, r, u, i, k]
                                for i in self.sets_I[u]
                                for k in self.sets_K[u]
                            )
                            + grb.quicksum(
                                self.x_vars[d, rdash, u, idash, kdash]
                                for idash in self.sets_I[u]
                                for kdash in self.sets_K[u]
                            )
                            - 1
                            <= self.y_vars[u, u, s, r, d, rdash],
                            name="constraint_same_node_edge_mapping_{0}_{1}_{2}_{3}_{4}_{5}".format(
                                u, u, s, r, d, rdash
                            ),
                        )

    def set_hardware_constraints(self):
        self.f_vars = {
            (u, i, k): self.opt_model.addVar(
                vtype=grb.GRB.BINARY, name="f_{0}_{1}_{2}".format(u, i, k)
            )
            for u in self.set_U
            for i in self.sets_I[u]
            for k in self.sets_K[u]
        }
        for u in self.set_U:
            node = self.ecc.nodes[u]
            group_islands = node.groups_with_same_dvfs_island()
            for island_id in range(len(group_islands)):
                group_island = group_islands[island_id]
                if len(group_island) > 1:
                    for i in group_island:
                        for k in self.sets_K[u]:
                            self.opt_model.addConstr(
                                grb.quicksum(
                                    self.x_vars[j, r, u, idash, kdash] / (len(self.set_J) * self.set_R[j])
                                    for j in self.set_J
                                    for r in range(self.set_R[j])
                                    for idash in group_island
                                    for kdash in self.sets_K[u]
                                    if kdash != k
                                ) <=
                                self.f_vars[u, i, k],
                                name="constraint_islands_not_selected_dvfs_{0}_{1}_{2}".format(u, i, k),
                            )
                            self.opt_model.addConstr(
                                grb.quicksum(
                                    self.f_vars[u, i, kdash]
                                    for kdash in self.sets_K[u]
                                ) <=
                                len(self.sets_K[u]) - 1,
                                name="constraint_select_same_dvfs_for_an_island_{0}_{1}".format(u, i),
                            )

    def set_constraints(self):
        self.set_src_sink_constraints()
        self.set_task_mapping_constraints()
        self.set_network_constraints()
        self.set_hardware_constraints()

    def get_objective_function(self):
        # Objective function: energy
        objective = grb.quicksum(
            self.ecc.nodes[u].get_base_power() * self.z_vars[u] for u in self.set_U
        )
        objective += grb.quicksum(
            self.ecc.nodes[u].get_task_energy(
                i,
                self.task_graph.tasks[j].workload,
                self.task_graph.tasks[j].max_width,
                self.task_graph.tasks[j].type,
                k,
            )
            * self.x_vars[j, r, u, i, k]
            for u in self.set_U
            for i in self.sets_I[u]
            for j in self.set_J
            for r in range(self.set_R[j])
            for k in self.sets_K[u]
        )
        objective += grb.quicksum(
            self.ecc.get_comm_energy(u, v, self.task_graph.edges[(s, d)].weight)
            * self.y_vars[u, v, s, r, d, rdash]
            for u, v in self.ecc.network_links
            for s, d in self.task_graph.edges
            for r in range(self.set_R[s])
            for rdash in range(self.set_R[d])
        )
        objective += grb.quicksum(
            self.y_vars[u, v, s, r, d, rdash] * 100
            for u in self.set_U
            for v in self.set_U
            for s, d in self.task_graph.edges
            for r in range(self.set_R[s])
            for rdash in range(self.set_R[d])
        )

        return objective

    def optimize(self):
        self.set_constraints()
        objective = self.get_objective_function()

        self.opt_model.ModelSense = grb.GRB.MINIMIZE
        self.opt_model.setObjective(objective)

        start_time = time.perf_counter()
        self.opt_model.optimize()
        end_time = time.perf_counter()

        optimization_time = end_time - start_time
        status = OPT_STATUS.INFEASIBLE
        if self.opt_model.status == 9:
            status = OPT_STATUS.TIMEOUT
        elif self.opt_model.SolCount > 0 and status != OPT_STATUS.TIMEOUT:
            status = OPT_STATUS.FEASIBLE
        return {"status": status, "opt_time": optimization_time}

    def get_results(self, status, opt_time, method, method_type, preserve_mapping_level):
        num_nodes = self.ecc.get_num_nodes()
        timeout = False
        if status == OPT_STATUS.TIMEOUT:
            timeout = True
        if self.opt_model.SolCount >= 1:
            if timeout:
                is_feasible = self.check_required_constraint()
                if not is_feasible:
                    time_df = pd.DataFrame(
                        {
                            "time": [opt_time],
                            "status": [OPT_STATUS.TIMEOUT.value],
                            "objective_value": [0.0],
                            "deadline": [self.deadline],
                            "method": [method],
                            "method_type": [method_type],
                            "preserve_mapping_level": [preserve_mapping_level],
                        }
                    )
                    return {
                        "status": OPT_STATUS.TIMEOUT,
                        "opt_time_df": time_df,
                        "deadline": [self.deadline],
                        "method": [method],
                        "method_type": [method_type],
                        "preserve_mapping_level": [preserve_mapping_level],
                    }

            opt_df = pd.DataFrame.from_dict(
                self.x_vars, orient="index", columns=["variable_object"]
            )
            opt_df.index = pd.MultiIndex.from_tuples(
                opt_df.index, names=["task", "replica",
                                     "node", "group", "frequency"]
            )
            opt_df.reset_index(inplace=True)
            opt_df["solution_value"] = opt_df["variable_object"].apply(
                lambda item: item.X
            )
            opt_df.drop(columns=["variable_object"], inplace=True)
            opt_df.sort_values(by=["task"], inplace=True)

            mapping_df = opt_df[opt_df.solution_value > 0.5]

            y_df = pd.DataFrame.from_dict(
                self.y_vars, orient="index", columns=["variable_object"]
            )
            y_df.index = pd.MultiIndex.from_tuples(
                y_df.index,
                names=[
                    "link_source",
                    "link_target",
                    "edge_source",
                    "edge_source_replica",
                    "edge_target",
                    "edge_target_replica",
                ],
            )
            y_df.reset_index(inplace=True)
            y_df["solution_value"] = y_df["variable_object"].apply(
                lambda item: item.X)
            y_df.drop(columns=["variable_object"], inplace=True)
            y_df_exp = y_df[y_df.solution_value > 0.5]

            z_df = pd.DataFrame.from_dict(
                self.z_vars, orient="index", columns=["variable_object"]
            )
            z_df["solution_value"] = z_df["variable_object"].apply(
                lambda item: item.X)
            z_df.drop(columns=["variable_object"], inplace=True)

            active_nodes = z_df["solution_value"].tolist()
            active_nodes = [int(i) for i in active_nodes]
            total_node_energy = 0.0
            nodes_base_energies = [0.0] * num_nodes
            for i in range(len(active_nodes)):
                nodes_base_energies[i] = (
                        self.ecc.nodes[i].get_base_power(
                        ) * self.deadline * active_nodes[i]
                )
                total_node_energy += nodes_base_energies[i]
                if active_nodes[i] == 0 and self.ecc.nodes[i].status != NodeStatus.FAILED:
                    self.ecc.nodes[i].status = NodeStatus.OFF

            task_ids = mapping_df["task"].tolist()
            node_mapping = mapping_df["node"].tolist()
            group_mapping = mapping_df["group"].tolist()
            assigned_freqs = mapping_df["frequency"].tolist()
            replicas_ids = mapping_df["replica"].tolist()
            total_task_energy = 0.0
            node_computational_energies = [0.0] * num_nodes
            task_energies = [0.0] * len(task_ids)
            task_runtimes = [0.0] * len(task_ids)

            task_mapping_output_df = pd.DataFrame(
                columns=[
                    "node",
                    "node_layer",
                    "instance",
                    "task",
                    "task_name",
                    "task_type",
                    "replica",
                    "group",
                    "frequency",
                    "energy",
                    "execution_time",
                    "status",
                ]
            )

            for i in range(len(task_ids)):
                task_energy = self.ecc.nodes[node_mapping[i]].get_task_energy(
                    group_mapping[i],
                    self.task_graph.tasks[task_ids[i]].workload,
                    self.task_graph.tasks[task_ids[i]].max_width,
                    self.task_graph.tasks[task_ids[i]].type,
                    assigned_freqs[i],
                )
                node_computational_energies[node_mapping[i]] += task_energy
                task_energies[i] = task_energy
                task_runtimes[i] = self.ecc.nodes[node_mapping[i]].get_task_runtime(
                    group_mapping[i],
                    self.task_graph.tasks[task_ids[i]].workload,
                    self.task_graph.tasks[task_ids[i]].max_width,
                    self.task_graph.tasks[task_ids[i]].type,
                    assigned_freqs[i],
                )

                replica_status = TaskStatus.ACTIVE.value if replicas_ids[
                                                                i] == 0 else TaskStatus.DEACTIVATED.value
                task_mapping_output_df.loc[i] = [
                    node_mapping[i],
                    self.ecc.nodes[node_mapping[i]].layer,
                    self.task_graph.tasks[task_ids[i]].instance,
                    task_ids[i],
                    self.task_graph.tasks[task_ids[i]].name,
                    self.task_graph.tasks[task_ids[i]].type,
                    replicas_ids[i],
                    group_mapping[i],
                    assigned_freqs[i],
                    task_energies[i],
                    task_runtimes[i],
                    replica_status,
                ]

                # Only consider energy of primary tasks, as backup tasks are not active in the current step.
                if replicas_ids[i] == 0:
                    total_task_energy += task_energy

            comm_source_nodes = y_df_exp["link_source"].tolist()
            comm_target_nodes = y_df_exp["link_target"].tolist()
            comm_source_edges = y_df_exp["edge_source"].tolist()
            comm_source_edges_replicas = y_df_exp["edge_source_replica"].tolist(
            )
            comm_target_edges = y_df_exp["edge_target"].tolist()
            comm_target_edges_replicas = y_df_exp["edge_target_replica"].tolist(
            )
            total_comm_energy = 0.0
            comm_node_energies = [0.0] * num_nodes

            edge_mapping_output_df = pd.DataFrame(
                columns=[
                    "src_node",
                    "src_node_layer",
                    "target_node",
                    "target_node_layer",
                    "src_task",
                    "src_task_name",
                    "src_task_type",
                    "src_task_replica",
                    "target_task",
                    "target_task_name",
                    "target_task_type",
                    "target_task_replica",
                ]
            )
            for i in range(len(comm_source_nodes)):
                consumed_energy = self.ecc.get_comm_energy(
                    comm_source_nodes[i],
                    comm_target_nodes[i],
                    self.task_graph.edges[
                        (comm_source_edges[i], comm_target_edges[i])
                    ].weight,
                )
                comm_node_energies[comm_source_nodes[i]] += consumed_energy / 2
                comm_node_energies[comm_target_nodes[i]] += consumed_energy / 2

                edge_mapping_output_df.loc[i] = [
                    comm_source_nodes[i],
                    self.ecc.nodes[comm_source_nodes[i]].layer,
                    comm_target_nodes[i],
                    self.ecc.nodes[comm_target_nodes[i]].layer,
                    comm_source_edges[i],
                    self.task_graph.tasks[comm_source_edges[i]].name,
                    self.task_graph.tasks[comm_source_edges[i]].type,
                    comm_source_edges_replicas[i],
                    comm_target_edges[i],
                    self.task_graph.tasks[comm_target_edges[i]].name,
                    self.task_graph.tasks[comm_target_edges[i]].type,
                    comm_target_edges_replicas[i],
                ]

                # Both primary and backup tasks consume communication energy, as backup tasks also transfer their input data to the assigned nodes.
                total_comm_energy += consumed_energy

            node_energies = [0.0] * num_nodes
            for i in range(num_nodes):
                node_energies[i] = (
                        node_computational_energies[i]
                        + nodes_base_energies[i]
                        + comm_node_energies[i]
                )

            data = {
                "node": range(len(node_computational_energies)),
                "computation": node_computational_energies,
                "base_energy": nodes_base_energies,
                "communication": comm_node_energies,
                "overall": node_energies,
                "power": [
                    round(node_energies[i] / self.deadline, 3) for i in range(num_nodes)
                ],
            }
            nodes_energy_df = pd.DataFrame(data)

            overall_energy_data = {
                "base_energy": [total_node_energy],
                "communication": [total_comm_energy],
                "computation": [total_task_energy],
                "overall": [total_node_energy + total_task_energy + total_comm_energy],
                "power": [
                    round(
                        (total_node_energy + total_task_energy + total_comm_energy)
                        / self.deadline,
                        3,
                    )
                ],
            }

            overall_energy_df = pd.DataFrame(overall_energy_data)

            time_df = pd.DataFrame(
                {
                    "time": [opt_time],
                    "status": [status.value],
                    "objective_value": [self.opt_model.objVal],
                    "deadline": [self.deadline],
                    "method": [method],
                    "method_type": [method_type],
                    "preserve_mapping_level": [preserve_mapping_level],
                }
            )

            result = self.get_system_info()
            result.update(
                {
                    "status": status,
                    "mapping_df": mapping_df,
                    "links_mapping_df": y_df,
                    "nodes_energy_df": nodes_energy_df,
                    "overall_energy_df": overall_energy_df,
                    "task_mapping_output_df": task_mapping_output_df,
                    "edge_mapping_output_df": edge_mapping_output_df,
                    "node_status_df": z_df,
                    "opt_time_df": time_df,
                }
            )

            return result

        else:
            time_df = pd.DataFrame(
                {
                    "time": [opt_time],
                    "status": [OPT_STATUS.INFEASIBLE.value],
                    "objective_value": [0.0],
                    "deadline": [self.deadline],
                    "method": [method],
                    "method_type": [method_type],
                    "preserve_mapping_level": [preserve_mapping_level],

                }
            )
            return {
                "status": OPT_STATUS.INFEASIBLE,
                "opt_time_df": time_df,
                "deadline": [self.deadline],
                "method": [method],
                "method_type": [method_type],
                "preserve_mapping_level": [preserve_mapping_level],
            }
