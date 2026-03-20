from data.configs.optimizer_config import CONFIG
from data.test_cases.RandomDAGs.same_arch.STRICT.test_case_static_dynamic_medium import config as same_arch_strict_static_dynamic_medium
from data.test_cases.RandomDAGs.same_arch.STRICT.test_case_symmetric_medium import config as same_arch_strict_symmetric_medium
from data.test_cases.RandomDAGs.same_arch.RELAXED.test_case_static_dynamic_medium import config as same_arch_relaxed_static_dynamic_medium
from data.test_cases.RandomDAGs.same_arch.RELAXED.test_case_symmetric_medium import config as same_arch_relaxed_symmetric_medium
from data.test_cases.RandomDAGs.add_edge.STRICT.test_case_static_dynamic_medium import config as add_edge_strict_static_dynamic_medium
from data.test_cases.RandomDAGs.add_edge.STRICT.test_case_symmetric_medium import config as add_edge_strict_symmetric_medium
from data.test_cases.RandomDAGs.add_edge.RELAXED.test_case_static_dynamic_medium import config as add_edge_relaxed_static_dynamic_medium
from data.test_cases.RandomDAGs.add_edge.RELAXED.test_case_symmetric_medium import config as add_edge_relaxed_symmetric_medium

import sys
import time
import copy

from src.runner import Runner

if __name__ == "__main__":
    if len(sys.argv) < 9:
        print("Please specify system architecture (SAME|ADD_EDGE), env (STRICT|RELAXED), deadline (LOOSE|MODERATE|TIGHT), deadline type (CONST|DYNAMIC), method (ILP|SAST), graph size (SMALL|MEDIUM|LARGE), Start_index and end_index!")
        sys.exit(1)

    sys_arch = sys.argv[1]
    env = sys.argv[2]
    deadline = sys.argv[3]
    deadline_type = sys.argv[4]
    method = sys.argv[5]
    size = sys.argv[6].lower()
    start_index = int(sys.argv[7])
    end_index = int(sys.argv[8])

    ids = range(start_index, end_index)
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
            for idx in ids:
                run_config_copy = copy.deepcopy(run_config)
                for step in range(0,1):
                    for tg_idx in range(len(run_config_copy["steps"][step]["task_graph"])):
                        run_config_copy["steps"][step]["task_graph"][tg_idx]["path"] = \
                            run_config_copy["steps"][step]["task_graph"][tg_idx][
                                "path"].format(SIZE=size, ID=idx)

                run_config_copy["output_dir"] = run_config["output_dir"].format(TIME=str(timestamp),
                                                                                SIZE=size,
                                                                                DEADLINE_TYPE=run_config[
                                                                                    "deadline_type"],
                                                                                DEADLINE=run_config["deadline"],
                                                                                ENV=run_config["env"],
                                                                                METHOD=run_config["method"],
                                                                                METHOD_TYPE=run_config["method_type"],
                                                                                IDX=idx)

                if deadline_type == "CONST":
                    if run_config_copy["base_run_config"] == run_config_copy["id"]:
                        preset_deadline = 0.0
                    else:
                        preset_deadline = preset_deadlines["ID_" + str(idx) + "_" + run_config_copy["base_run_config"]]
                else:
                    preset_deadline = 0.0
                symmetric_level = 1
                # if "SYMMETRIC" in run_config_copy["method_type"]:
                #     symmetric_level = run_config_copy["level"]
                runner = Runner(CONFIG, run_config_copy["env"], run_config_copy["deadline"],
                                run_config["deadline_type"],
                                symmetric_level=symmetric_level)
                runner.initialize_sys_arch(run_config_copy["sys_arch"])
                deadlines = runner.run(run_config_copy, preset_deadline=preset_deadline)
                if deadline_type == "CONST" and run_config_copy["base_run_config"] == run_config_copy["id"]:
                    preset_deadlines["ID_" + str(idx) + "_" + run_config_copy["id"]] = deadlines["deadlines"][0]
