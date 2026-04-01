from src.component.architecture.strict_ecc import StrictECC
from src.component.architecture.relaxed_ecc import RelaxedECC
from src.component.tasks.relaxed_task_graph import RelaxedTaskGraph
from src.component.tasks.task_graph import TaskGraph
from src.optimizer.ilp.relaxedOptimizer import RelaxedOptimizer
from src.optimizer.ilp.strictOptimizer import StrictOptimizer
from src.optimizer.sast.relaxedHeuristic import RelaxedSAST
from src.optimizer.sast.strictHeuristic import StrictSAST
from src.optimizer.optimizerStatus import Status as OPT_STATUS
from src.component.architecture.node_status import Status as NodeStatus
from src.optimizer.preserve_mapping_levels import Level as PreserveMappingLevel

import pandas as pd

import igraph
import logging
import copy


class Runner:
    def __init__(self, config, env_str, deadline):
        self.opt_timeout = config["timeout"]
        self.deadline = deadline
        self.deadline_coeff = config["deadline_coeff"][deadline]
        self.env = env_str
        self.init_sys_arch = {}
        self.env_config = config["env"]
        ecc_config = {"STRICT": StrictECC, "RELAXED": RelaxedECC}
        task_graph_config = {"STRICT": TaskGraph, "RELAXED": RelaxedTaskGraph}

        self.ecc = ecc_config[env_str](self.env_config)
        self.task_graph = task_graph_config[env_str]()

        logging.basicConfig(
            level=logging.INFO,
            format="[%(asctime)s] %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    def initialize_sys_arch(self, sys_arch):
        self.init_sys_arch = sys_arch
        self.ecc.add_multiple_nodes(sys_arch["nodes"])
        self.ecc.add_multiple_links(sys_arch["links"])

    def reset_sys_arch(self):
        self.ecc.nodes = []
        self.ecc.network_links = []
        self.ecc.add_multiple_nodes(self.init_sys_arch["nodes"])
        self.ecc.add_multiple_links(self.init_sys_arch["links"])

    def extract_run_config(self, run_conf):
        preserve_mapping_level = run_conf["optimizer_configs"].get("preserve_mapping_level", "DISABLED").upper()
        level_mapping = {attr.name: attr for attr in PreserveMappingLevel}
        preserve_mapping_level = level_mapping.get(
            preserve_mapping_level, PreserveMappingLevel.DISABLED
        )
        
        return {
            "steps": run_conf["steps"],
            "method": run_conf["optimizer_configs"]["method"],
            "method_type": run_conf["optimizer_configs"]["method_type"],
            "preserve_mapping_level": preserve_mapping_level,
            "backup": max(run_conf["optimizer_configs"].get("backup", 0), 0),
        }

    def parse_task_graph(self, task_graph):
        for app_idx in range(len(task_graph)):
            for j in range(task_graph[app_idx]["instances"]):
                tg = igraph.load(task_graph[app_idx]["path"])
                self.task_graph.add_tasks(tg)

    def parse_sys_arch(self, sys_arch):
        sys_arch_nodes = sys_arch["nodes"]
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
                },
                "SAST": {"ITERATIVE_FAILURE": StrictSAST},
            },
            "RELAXED": {
                "ILP": {
                    "ITERATIVE_FAILURE": RelaxedOptimizer,
                },
                "SAST": {"ITERATIVE_FAILURE": RelaxedSAST},
            },
        }
        return optimizers[self.env][method][method_type](
                self.task_graph, self.ecc, self.opt_timeout
            )

    def run(self, run_conf, preset_deadline=0.0):
        run_config = self.extract_run_config(run_conf)
        steps = run_config["steps"]
        method = run_config["method"]
        method_type = run_config["method_type"]
        preserve_mapping_level = run_config["preserve_mapping_level"]
        backup = run_config["backup"]
        self.task_graph.backup = backup

        logging.info(
            f'Running {run_conf["id"]} by {self.env}_{method}_{method_type}...'
        )
        logging.info(f"Preserve mapping level: {preserve_mapping_level}")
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
            optimizer = self.get_optimizer(method, method_type)
            
            deadline = optimizer.set_deadline(
                self.deadline_coeff,
                preset_deadline=initial_deadline
            )

            deadlines.append(deadline)
            if initial_deadline == 0.0:
                initial_deadline = deadline

            logging.info(f"DEADLINE for STEP {step}: {deadline:.2f} seconds")
            if step < 2:
                fault_free_results = copy.deepcopy(opt_result)

            logging.info(f"Preserving mapping level: {preserve_mapping_level}")
            
            optimizer.initialize_variables()
            optimizer.pre_map_tasks(fault_free_results, preserve_mapping_level)
            opt_info = optimizer.optimize()

            result_path = run_conf["output_dir"]
            if method_type == "DYNAMIC":
                result_path = result_path + "STEP" + str(step) + "/"

            if "SYMMETRIC" in method_type:
                opt_result = optimizer.get_symmetrical_results(
                    opt_info["status"], opt_info["opt_time"], self.symmetrical_level
                )
            else:
                opt_result = optimizer.get_results(
                    opt_info["status"], opt_info["opt_time"]
                )

            optimizer.print_results(opt_result, result_path)

            logging.info(
                f'Optimizer: {self.env}_{method}_{method_type} Status: {opt_info["status"].value}'
            )

        return {"deadlines": deadlines}
