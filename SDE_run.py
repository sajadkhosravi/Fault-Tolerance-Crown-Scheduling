from data.configs.optimizer_config import CONFIG
from data.test_cases.SDE.same_arch.STRICT.test_case_static_dynamic_large import config as same_arch_strict_static_dynamic_medium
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
    if len(sys.argv) < 6:
        print("Please specify system architecture (SAME|ADD_EDGE), env (STRICT|RELAXED), deadline (LOOSE|MODERATE|TIGHT), deadline type (CONST|DYNAMIC), and method (ILP|SAST)!")
        sys.exit(1)

    sys_arch = sys.argv[1]
    env = sys.argv[2]
    deadline = sys.argv[3]
    deadline_type = sys.argv[4]
    method = sys.argv[5]


    configs = {
        "SAME": {
            "STRICT": {
                "STATIC_DYNAMIC": same_arch_strict_static_dynamic_medium,
                "SYMMETRIC": same_arch_strict_symmetric_medium
            },
            "RELAXED": {
                "STATIC_DYNAMIC": same_arch_relaxed_static_dynamic_medium,
                "SYMMETRIC": same_arch_relaxed_symmetric_medium
            }
        },
        "ADD_EDGE": {
            "STRICT": {
                "STATIC_DYNAMIC": add_edge_strict_static_dynamic_medium,
                "SYMMETRIC": add_edge_strict_symmetric_medium
            },
            "RELAXED": {
                "STATIC_DYNAMIC": add_edge_relaxed_static_dynamic_medium,
                "SYMMETRIC": add_edge_relaxed_symmetric_medium
            }
        }
    }

    timestamp = int(time.time())

    # method_types = ["STATIC_DYNAMIC", "SYMMETRIC"]
    method_types = ["STATIC_DYNAMIC"]


    for method_type in method_types:

        config = configs[sys_arch][env][method_type]
        config.deadline = deadline
        config.deadline_type = deadline_type
        config.method = method

        preset_deadlines = {}
        for run_config in config.run_configs:
            run_config["output_dir"] = run_config["output_dir"].format(TIME=str(timestamp),
                                                                       DEADLINE_TYPE=run_config["deadline_type"],
                                                                       DEADLINE=run_config["deadline"],
                                                                       ENV=run_config["env"],
                                                                       METHOD=run_config["method"],
                                                                       METHOD_TYPE=run_config["method_type"])
            if deadline_type == "CONST":
                if run_config["base_run_config"] == run_config["id"]:
                    preset_deadline = 0.0
                else:
                    preset_deadline = preset_deadlines[run_config["base_run_config"]]
            else:
                preset_deadline = 0.0
            symmetric_level = 1
            # if "SYMMETRIC" in run_config["method_type"]:
            #     symmetric_level = run_config["level"]
            runner = Runner(CONFIG, run_config["env"], run_config["deadline"], run_config["deadline_type"], symmetric_level=symmetric_level)
            runner.initialize_sys_arch(run_config["sys_arch"])
            deadlines = runner.run(run_config, preset_deadline=preset_deadline)
            if deadline_type == "CONST" and run_config["base_run_config"] == run_config["id"]:
                preset_deadlines[run_config["id"]] = deadlines["deadlines"][0]

