from data.configs.optimizer_config import CONFIG
from SDE_STRICT_ILP_ADD_EDGE import run_configs as sde_strict_ilp_run_configs_with_add_edge
from SDE_RELAXED_ILP_ADD_EDGE import run_configs as sde_relaxed_ilp_run_configs_with_add_edge

import time

from src.runner import Runner

timestamp = int(time.time())


for run_config in sde_strict_ilp_run_configs_with_add_edge:
    run_config["output_dir"] = run_config["output_dir"].format(TIME=str(timestamp), DEADLINE=run_config["deadline"],
                                                               ENV=run_config["env"], METHOD=run_config["method"],
                                                               METHOD_TYPE=run_config["method_type"])
    runner = Runner(CONFIG, run_config["env"], run_config["deadline"], run_config["deadline_type"])
    runner.initialize_sys_arch(run_config["sys_arch"])
    runner.run(run_config)


for run_config in sde_relaxed_ilp_run_configs_with_add_edge:
    run_config["output_dir"] = run_config["output_dir"].format(TIME=str(timestamp), DEADLINE=run_config["deadline"],
                                                               ENV=run_config["env"], METHOD=run_config["method"],
                                                               METHOD_TYPE=run_config["method_type"])
    runner = Runner(CONFIG, run_config["env"], run_config["deadline"], run_config["deadline_type"])
    runner.initialize_sys_arch(run_config["sys_arch"])
    runner.run(run_config)
