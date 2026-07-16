from src.component.architecture.strict_ecc import StrictECC
from src.component.architecture.relaxed_ecc import RelaxedECC
from src.component.tasks.relaxed_task_graph import RelaxedTaskGraph
from src.component.tasks.task_graph import TaskGraph
from src.optimizer.ilp.iterative_failure.if_relaxed_optimizer import RelaxedOptimizer
from src.optimizer.ilp.iterative_failure.if_strict_optimizer import StrictOptimizer
from src.optimizer.sast.iterative_failure.if_relaxed_heuristic import RelaxedSAST
from src.optimizer.sast.iterative_failure.if_strict_heuristic import StrictSAST
from src.optimizer.sast.primary_backup_one_step.os_strict_heuristic import OneStepStrictSAST
from src.optimizer.sast.primary_backup_one_step.os_relaxed_heuristic import OneStepRelaxedSAST
from src.optimizer.sast.primary_backup_two_steps.ts_strict_heuristic import TwoStepsStrictSAST
from src.optimizer.sast.primary_backup_two_steps.ts_relaxed_heuristic import TwoStepsRelaxedSAST
from src.optimizer.sast.buddy_node.bn_strict_heuristic import BuddyNodeStrictSAST
from src.optimizer.sast.buddy_node.bn_relaxed_heuristic import BuddyNodeRelaxedSAST
from src.optimizer.ilp.primary_backup_two_steps.ts_strict_optimizer import TwoStepsStrictOptimizer
from src.optimizer.ilp.primary_backup_two_steps.ts_relaxed_optimizer import TwoStepsRelaxedOptimizer
from src.optimizer.ilp.primary_backup_one_step.os_strict_optimizer import OneStepStrictOptimizer
from src.optimizer.ilp.primary_backup_one_step.os_relaxed_optimizer import OneStepRelaxedOptimizer
from src.optimizer.ilp.buddy_node.bn_strict_optimizer import BuddyNodeStrictOptimizer
from src.optimizer.ilp.buddy_node.bn_relaxed_optimizer import BuddyNodeRelaxedOptimizer
from src.optimizer.optimizer_enums import Method, Status as OPT_STATUS
from src.component.architecture.node_status import Status as NodeStatus
from src.optimizer.optimizer_enums import MappingLevel as PreserveMappingLevel

import pandas as pd

import igraph
import logging
import copy
import os.path as path


class Runner:
    def __init__(self, config, env_str, deadline):
        self.opt_timeout = config["timeout"]
        self.deadline = deadline
        self.deadline_coeff = config["deadline_coeff"][deadline]
        self.env = env_str
        self.init_sys_arch = {}
        self.env_config = config["env"]
        ecc_config = {"STRICT": StrictECC, "RELAXED": RelaxedECC}
        task_graph_config = {"STRICT": TaskGraph, "RELAXED": TaskGraph} #TODO: Need to change to RelaxedTaskGraph for Journal Version.

        self.ecc = ecc_config[env_str](self.env_config)
        self.task_graph = task_graph_config[env_str]()

        logging.basicConfig(
            level=logging.INFO,
            format="[%(asctime)s] %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    def initialize_sys_arch(self, sys_arch, disabled_frequencies = False):
        self.init_sys_arch = sys_arch
        self.ecc.add_multiple_nodes(sys_arch["nodes"])
        self.ecc.add_multiple_links(sys_arch["links"])
        self.ecc.add_buddy_nodes(sys_arch.get("buddy_nodes", []))
        if disabled_frequencies:
            for node in self.ecc.nodes:
                node.remove_disabled_frequencies()

    def reset_sys_arch(self):
        self.ecc.nodes = []
        self.ecc.network_links = []
        self.ecc.buddy_nodes = []
        self.ecc.add_multiple_nodes(self.init_sys_arch["nodes"])
        self.ecc.add_multiple_links(self.init_sys_arch["links"])
        self.ecc.add_buddy_nodes(self.init_sys_arch.get("buddy_nodes", []))

    def extract_run_config(self, run_conf):
        return {
            "steps": run_conf["steps"],
            "method": run_conf["optimizer_configs"]["method"],
            "method_type": run_conf["optimizer_configs"]["method_type"],
            "preserve_mapping_level": run_conf["optimizer_configs"].get(
                "preserve_mapping_level", PreserveMappingLevel.DISABLED
            ),
            "backup": max(run_conf["optimizer_configs"].get("backup", 0), 0),
        }

    def parse_task_graph(self, task_graph):
        for app_idx in range(len(task_graph)):
            for j in range(task_graph[app_idx]["instances"]):
                tg = igraph.load(task_graph[app_idx]["path"])
                self.task_graph.add_tasks(tg)

    def parse_sys_arch(self, sys_arch):
        sys_arch_nodes = sys_arch["nodes"]
        self.ecc.reset_nodes_status()
        for node_layer in sys_arch_nodes.keys():
            for node in sys_arch_nodes[node_layer]:
                node_id = self.ecc.get_node_id(node_layer, int(node["id"]))
                if node["type"] == "FAILED":
                    self.ecc.nodes[node_id].status = NodeStatus.FAILED

    def parse_step(self, step):
        if "task_graph" in step:
            self.parse_task_graph(step["task_graph"])
        if "sys_arch" in step:
            self.parse_sys_arch(step["sys_arch"])

    def get_optimizer(self, method, method_type):
        optimizers = {
            "STRICT": {
                "ILP": {
                    "ITERATIVE_FAILURE": StrictOptimizer,
                    "PRIMARY_BACKUP_TWO_STEPS": TwoStepsStrictOptimizer,
                    "PRIMARY_BACKUP_ONE_STEP": OneStepStrictOptimizer,
                    "PRIMARY_BACKUP_BUDDY_NODE_DEADLINE": BuddyNodeStrictOptimizer,
                    "PRIMARY_BACKUP_BUDDY_NODE_CORE": BuddyNodeStrictOptimizer,
                },
                "SAST": {
                    "ITERATIVE_FAILURE": StrictSAST,
                    "PRIMARY_BACKUP_TWO_STEPS": TwoStepsStrictSAST,
                    "PRIMARY_BACKUP_ONE_STEP": OneStepStrictSAST,
                    "PRIMARY_BACKUP_BUDDY_NODE_DEADLINE": BuddyNodeStrictSAST,
                    "PRIMARY_BACKUP_BUDDY_NODE_CORE": BuddyNodeStrictSAST,
                },
            },
            "RELAXED": {
                "ILP": {
                    "ITERATIVE_FAILURE": RelaxedOptimizer,
                    "PRIMARY_BACKUP_TWO_STEPS": TwoStepsRelaxedOptimizer,
                    "PRIMARY_BACKUP_ONE_STEP": OneStepRelaxedOptimizer,
                    "PRIMARY_BACKUP_BUDDY_NODE_DEADLINE": BuddyNodeRelaxedOptimizer,
                    "PRIMARY_BACKUP_BUDDY_NODE_CORE": BuddyNodeRelaxedOptimizer,
                },
                "SAST": {
                    "ITERATIVE_FAILURE": RelaxedSAST,
                    "PRIMARY_BACKUP_TWO_STEPS": TwoStepsRelaxedSAST,
                    "PRIMARY_BACKUP_ONE_STEP": OneStepRelaxedSAST,
                    "PRIMARY_BACKUP_BUDDY_NODE_DEADLINE": BuddyNodeRelaxedSAST,
                    "PRIMARY_BACKUP_BUDDY_NODE_CORE": BuddyNodeRelaxedSAST,
                },
            },
        }
        return optimizers[self.env][method][method_type]

    def run(self, run_conf, preset_deadline=0.0, large_constant = 1000):
        run_config = self.extract_run_config(run_conf)
        steps = run_config["steps"] if "steps" in run_config else []
        method = run_config["method"]
        method_type = run_config["method_type"]
        preserve_mapping_level = run_config["preserve_mapping_level"]
        backup = run_config["backup"]
        self.task_graph.backup = backup

        logging.info(
            f'Running {run_conf["id"]} by {self.env}_{method}_{method_type}...'
        )
        logging.info(f"Preserve mapping level: {preserve_mapping_level.value}")
        logging.info(f"Number of backup for each tasks: {self.task_graph.backup}")

        initial_deadline = preset_deadline
        opt_result = {
            "mapping_df": pd.DataFrame(),
            "links_mapping_df": pd.DataFrame(),
            "node_status_df": pd.DataFrame(),
        }
        deadlines = []
        for step in range(len(steps)):
            self.parse_step(steps[step])

            result_path = run_conf["optimizer_configs"]["output_dir"]
            result_path = path.join(result_path, run_conf["steps"][step]["name"])

            optimizer = self.get_optimizer(method, method_type)(
                self.task_graph, self.ecc, self.opt_timeout, result_path, step == 0, Method(method_type), large_constant
            )

            deadline = optimizer.set_deadline(
                self.deadline_coeff, preset_deadline=initial_deadline
            )

            deadlines.append(deadline)
            if initial_deadline == 0.0:
                initial_deadline = deadline

            logging.info(f"DEADLINE for STEP {step}: {deadline:.2f} seconds")
            if step < 2:
                fault_free_results = copy.deepcopy(opt_result)

            logging.info(f"Preserving mapping level: {preserve_mapping_level.value}")

            optimizer.initialize_variables()
            if preserve_mapping_level != PreserveMappingLevel.DISABLED:
                optimizer.pre_map_tasks(fault_free_results, preserve_mapping_level)
            opt_info = optimizer.optimize()

            opt_result = optimizer.get_results(opt_info["status"], opt_info["opt_time"], method, method_type, preserve_mapping_level.value)

            optimizer.print_results(opt_result, result_path)

            logging.info(
                f'Optimizer: {self.env}_{method}_{method_type} Status: {opt_info["status"].value}'
            )
            if step == 0 and (opt_info["status"] == OPT_STATUS.INFEASIBLE):# or opt_info["status"] == OPT_STATUS.TIMEOUT):
                logging.warning(
                    f"Optimization is infeasible at step {step} with deadline {deadline:.2f} seconds. Stopping further steps."
                )
                break

        return {"deadlines": deadlines}
