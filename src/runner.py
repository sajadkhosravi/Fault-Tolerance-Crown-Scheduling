from src.component.architecture.strict_ecc import StrictECC
from src.component.architecture.relaxed_ecc import RelaxedECC
from src.component.tasks.relaxed_task_graph import RelaxedTaskGraph
from src.component.tasks.task_graph import TaskGraph
from src.optimizer.ilp.relaxedOptimizer import RelaxedOptimizer
from src.optimizer.ilp.strictOptimizer import StrictOptimizer
from src.optimizer.sast.relaxedHeuristic import RelaxedSAST
from src.optimizer.sast.strictHeuristic import StrictSAST
from src.optimizer.optimizerStatus import Status as OPT_STATUS

import pandas as pd

import igraph
import logging
import copy


class Runner:
    def __init__(self, config, env_str, deadline, deadline_type, symmetric_level=1):
        self.opt_timeout = config["timeout"]
        self.deadline = deadline
        self.deadline_coeff = config["deadline_coeff"][deadline]
        self.deadline_type = deadline_type
        self.enable_const_deadline = 1 if deadline_type == "CONST" else 0
        self.env = env_str
        self.init_sys_arch = {}
        self.env_config = config["env"]
        self.symmetrical_level = symmetric_level
        ecc_config = {
            "STRICT": StrictECC,
            "RELAXED": RelaxedECC
        }
        task_graph_config = {
            "STRICT": TaskGraph,
            "RELAXED": RelaxedTaskGraph
        }
        self.optimizers = {
            "ILP": {
                "STRICT": StrictOptimizer,
                "RELAXED": RelaxedOptimizer
            },
            "SAST": {
                "STRICT": StrictSAST,
                "RELAXED": RelaxedSAST
            }
        }

        self.ecc = ecc_config[env_str](self.env_config)
        self.task_graph = task_graph_config[env_str]()

        logging.basicConfig(
            level=logging.INFO,
            format='[%(asctime)s] %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

    def initialize_sys_arch(self, sys_arch):
        self.init_sys_arch = sys_arch
        self.ecc.add_multiple_nodes(sys_arch["nodes"], symmetric_level=self.symmetrical_level)
        self.ecc.add_multiple_links(sys_arch["links"])

    def reset_sys_arch(self):
        self.ecc.nodes = []
        self.ecc.network_links = []
        self.ecc.add_multiple_nodes(self.init_sys_arch["nodes"], symmetric_level=self.symmetrical_level)
        self.ecc.add_multiple_links(self.init_sys_arch["links"])

    def run(self, run_conf, preset_deadline=0.0):
        steps = run_conf["steps"]
        method = run_conf["method"]
        method_type = run_conf["method_type"]
        preserve_mapping_level = run_conf["preserve_mapping_level"] if "preserve_mapping_level" in run_conf else None
        backup = run_conf["backup"] if "backup" in run_conf else 0
        self.task_graph.backup = backup if backup > 0  else 0

        logging.info(f'Running {run_conf["id"]} by {self.env}_{method}_{method_type}...')
        logging.info(f'Preserve mapping level: {preserve_mapping_level}')
        logging.info(f'Number of backup for each tasks: {self.task_graph.backup}')

        initial_deadline = preset_deadline
        opt_result = {
            "mapping_df": pd.DataFrame(),
            "links_mapping_df": pd.DataFrame(),
            "node_status_df": pd.DataFrame()
        }
        deadlines = []
        for step in range(len(steps)):
            if "task_graph" in steps[step]:
                for app_idx in range(len(steps[step]["task_graph"])):
                    for j in range(steps[step]["task_graph"][app_idx]["instances"]):
                        tg = igraph.load(steps[step]["task_graph"][app_idx]["path"])
                        self.task_graph.add_tasks(tg)

            failed_nodes = []
            if "sys_arch" in steps[step]:
                sys_arch_nodes = steps[step]["sys_arch"]["nodes"]
                for node_layer in sys_arch_nodes.keys():
                    for node in sys_arch_nodes[node_layer]:
                        node_id = self.ecc.get_node_id(node_layer, int(node["id"]))
                        failed_nodes.append(node_id)

            optimizer = self.optimizers[method][self.env](self.task_graph, self.ecc, self.opt_timeout)
            deadline = optimizer.set_deadline(
                self.deadline_coeff,
                symmetric_level=self.symmetrical_level,
                preset_deadline=initial_deadline * self.enable_const_deadline)

            deadlines.append(deadline)
            if initial_deadline == 0.0:
                initial_deadline = deadline

            logging.info(f'{deadline=}')
            if step < 2:
                fault_free_results = copy.deepcopy(opt_result)

            if preserve_mapping_level is not None:
                logging.info(f'Preserving mapping level: {preserve_mapping_level}')
            else:
                logging.info(f'Not preserving mapping level')
            optimizer.initialize_variables(fault_free_results, failed_nodes, preserve_mapping_level)
            opt_info = optimizer.optimize()

            result_path = run_conf["output_dir"]
            if method_type == "DYNAMIC":
                result_path = result_path + "STEP" + str(step) + "/"

            if "SYMMETRIC" in method_type:
                opt_result = optimizer.get_symmetrical_results(opt_info["status"], opt_info["opt_time"],
                                                               self.symmetrical_level)
            else:
                opt_result = optimizer.get_results(opt_info["status"], opt_info["opt_time"])

            optimizer.print_results(opt_result, result_path)

            logging.info(f'Optimizer: {self.env}_{method}_{method_type} Status: {opt_info["status"].value}')

        return {
            "deadlines": deadlines
        }