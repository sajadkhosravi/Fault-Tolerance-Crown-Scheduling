from data.configs.optimizer_config import CONFIG
from data.test_cases.SDE.same_arch.STRICT.small_env_baseline import config as strict_small_env_baseline
from data.test_cases.SDE.same_arch.STRICT.medium_env_baseline import config as strict_medium_env_baseline
from data.test_cases.SDE.same_arch.STRICT.large_env_baseline import config as strict_large_env_baseline
from data.test_cases.SDE.same_arch.STRICT.test_case_symmetric_medium import config as same_arch_strict_symmetric_medium
from data.test_cases.SDE.same_arch.RELAXED.test_case_static_dynamic_medium import config as same_arch_relaxed_static_dynamic_medium
from data.test_cases.SDE.same_arch.RELAXED.test_case_symmetric_medium import config as same_arch_relaxed_symmetric_medium
from data.test_cases.SDE.add_edge.STRICT.test_case_static_dynamic_medium import config as add_edge_strict_static_dynamic_medium
from data.test_cases.SDE.add_edge.STRICT.test_case_symmetric_medium import config as add_edge_strict_symmetric_medium
from data.test_cases.SDE.add_edge.RELAXED.test_case_static_dynamic_medium import config as add_edge_relaxed_static_dynamic_medium
from data.test_cases.SDE.add_edge.RELAXED.test_case_symmetric_medium import config as add_edge_relaxed_symmetric_medium

import time
import sys

from src.runner import Runner

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Please specify env (STRICT|RELAXED), env size (LARGE|MEDIUM|SMALL), deadline (LOOSE|MODERATE|TIGHT), and method (ILP|SAST)!")
        sys.exit(1)

    env = sys.argv[1]
    env_size = sys.argv[2]
    deadline = sys.argv[3]
    method = sys.argv[4]

    configs = {
        "STRICT": {
            "LARGE": strict_large_env_baseline,
            "MEDIUM": strict_medium_env_baseline,
            "SMALL": strict_small_env_baseline,
        },
        "RELAXED": {
            "STATIC_DYNAMIC": same_arch_relaxed_static_dynamic_medium,
            "SYMMETRIC": same_arch_relaxed_symmetric_medium
        }
    }

    timestamp = int(time.time())

    config = configs[env][env_size]
    config.deadline = deadline
    config.method = method

    preset_deadlines = {}
    for run_config in config.run_configs:
        run_config["output_dir"] = run_config["output_dir"].format(TIME=str(timestamp),
                                                                   DEADLINE_TYPE="CONST",
                                                                   DEADLINE=run_config["deadline"],
                                                                   ENV=run_config["env"],
                                                                   METHOD=run_config["method"],
                                                                   METHOD_TYPE=run_config["method_type"])
        if run_config["base_run_config"] == run_config["id"]:
            preset_deadline = 0.0
        else:
            preset_deadline = preset_deadlines[run_config["base_run_config"]]
        runner = Runner(CONFIG, run_config["env"], run_config["deadline"], run_config["deadline_type"])
        runner.initialize_sys_arch(run_config["sys_arch"])
        deadlines = runner.run(run_config, preset_deadline=preset_deadline)
        if run_config["base_run_config"] == run_config["id"]:
            preset_deadlines[run_config["id"]] = deadlines["deadlines"][0]
