from src.optimizer.ilp.primary_backup_two_steps.ts_strict_optimizer import TwoStepsStrictOptimizer
import gurobipy as grb

from src.optimizer.optimizer_enums import Method


class TwoStepsRelaxedOptimizer(TwoStepsStrictOptimizer):

    def __init__(self, task_graph, ecc, timeout, result_path, is_first_step=True, method_type=Method.PRIMARY_BACKUP_TWO_STEPS, large_constant = 1000):
        super().__init__(task_graph, ecc, timeout, result_path, is_first_step, method_type, large_constant)

    def set_network_constraints(self):
        # Constraint: force y_{u,v,r,s} to 1 if task graph edge (r,s) is mapped to network link (u,v)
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
                        grb.quicksum(self.y_vars[u, v, s, r, d, rdash] for u, v in self.ecc.network_links)
                        + grb.quicksum(self.y_vars[u, u, s, r, d, rdash] for u in self.set_U)
                        == 1,
                        name="constraint_all_edges_mapped_{0}_{1}_{2}_{3}".format(
                            s, r, d, rdash),
                    )

        # Constraint: no backwards data flow
        for u in self.set_U:
            for v in self.set_U:
                if u != v and self.ecc.nodes[u].layer_idx > self.ecc.nodes[v].layer_idx:
                    self.opt_model.addConstr(
                        grb.quicksum(
                            self.y_vars[u, v, s, r, d, rdash] for s, d in self.task_graph.edges for r in range(self.set_R[s]) for rdash in range(self.set_R[d])
                        )
                        == 0,
                        name="constraint_backwards_dataflow_{0}_{1}".format(u, v),
                    )

                # Constraint: no data flow inside layers except edge layer
                if (
                    u != v
                    and self.ecc.nodes[u].layer == self.ecc.nodes[v].layer
                    and self.ecc.nodes[u].layer != "EDGE"
                ):
                    self.opt_model.addConstr(
                        grb.quicksum(
                            self.y_vars[u, v, s, r, d, rdash] for s, d in self.task_graph.edges for r in range(self.set_R[s]) for rdash in range(self.set_R[d])
                        )
                        == 0,
                        name="constraint_backwards_dataflow_{0}_{1}".format(u, v),
                    )

        for u in self.set_U:
            if self.ecc.nodes[u].layer == "DEVICE":
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[u, v, s, r, d, rdash] * self.task_graph.edges[(s, d)].weight
                        for v in self.set_U
                        for s, d in self.task_graph.edges for r in range(self.set_R[s]) for rdash in range(self.set_R[d])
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
                        self.y_vars[v, u, s, r, d, rdash] * self.task_graph.edges[(s, d)].weight
                        for s, d in self.task_graph.edges for r in range(self.set_R[s]) for rdash in range(self.set_R[d])
                        for v in self.set_U
                        if self.ecc.nodes[v].layer == "DEVICE"
                        and (v, u) in self.ecc.network_links
                    )
                    <= self.ecc.get_node_incoming_links_volume(
                        u, "DEVICE", self.deadline
                    ),
                    name="constraint_download_bandwidth_edge_{0}_from_device".format(u),
                )
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[v, u, s, r, d, rdash] * self.task_graph.edges[(s, d)].weight
                        for s, d in self.task_graph.edges for r in range(self.set_R[s]) for rdash in range(self.set_R[d])
                        for v in self.set_U
                        if self.ecc.nodes[v].layer == "EDGE"
                        and (v, u) in self.ecc.network_links
                    )
                    <= self.ecc.get_node_incoming_links_volume(
                        u, "EDGE", self.deadline
                    ),
                    name="constraint_download_bandwidth_edge_{0}_from_edge".format(u),
                )
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[u, v, s, r, d, rdash] * self.task_graph.edges[(s, d)].weight
                        for s, d in self.task_graph.edges for r in range(self.set_R[s]) for rdash in range(self.set_R[d])
                        for v in self.set_U
                        if self.ecc.nodes[v].layer == "EDGE"
                        and (u, v) in self.ecc.network_links
                    )
                    <= self.ecc.get_node_outgoing_links_volume(
                        u, "EDGE", self.deadline
                    ),
                    name="constraint_upload_bandwidth_edge_{0}_to_edge".format(u),
                )
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[u, v, s, r, d, rdash] * self.task_graph.edges[(s, d)].weight
                        for s, d in self.task_graph.edges for r in range(self.set_R[s]) for rdash in range(self.set_R[d])
                        for v in self.set_U
                        if self.ecc.nodes[v].layer == "CLOUD"
                        and (u, v) in self.ecc.network_links
                    )
                    <= self.ecc.get_node_outgoing_links_volume(
                        u, "CLOUD", self.deadline
                    ),
                    name="constraint_upload_bandwidth_edge_{0}_to_cloud".format(u),
                )
            elif self.ecc.nodes[u].layer == "CLOUD":
                self.opt_model.addConstr(
                    grb.quicksum(
                        self.y_vars[v, u, s, r, d, rdash] * self.task_graph.edges[(s, d)].weight
                        for s, d in self.task_graph.edges for r in range(self.set_R[s]) for rdash in range(self.set_R[d])
                        for v in self.set_U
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