from data.configs.optimizer_config import CONFIG
from data.test_cases.SDE.same_arch.STRICT.small_env_baseline import (
    config as strict_small_env_baseline,
)
from data.test_cases.SDE.same_arch.STRICT.medium_env_baseline import (
    config as strict_medium_env_baseline,
)
from data.test_cases.SDE.same_arch.STRICT.large_env_baseline import (
    config as strict_large_env_baseline,
)
from data.test_cases.SDE.same_arch.RELAXED.small_env_baseline import (
    config as relaxed_small_env_baseline,
)
from data.test_cases.SDE.same_arch.RELAXED.medium_env_baseline import (
    config as relaxed_medium_env_baseline,
)
from data.test_cases.SDE.same_arch.RELAXED.large_env_baseline import (
    config as relaxed_large_env_baseline,
)

from src.runner import Runner

import time
import sys
import argparse


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Run SDE experiments with specified configuration parameters."
    )
    parser.add_argument(
        "env_type", choices=["STRICT", "RELAXED"], help="Environment type"
    )
    parser.add_argument(
        "env_size", choices=["LARGE", "MEDIUM", "SMALL"], help="Environment size"
    )
    parser.add_argument(
        "deadline",
        choices=["LOOSE", "MODERATE", "TIGHT"],
        help="Deadline constraint type",
    )
    parser.add_argument("method", choices=[
                        "ILP", "SAST"], help="Optimization method")
    return parser.parse_args()


def load_test_case(env_type, env_size, deadline, method):
    test_cases = {
        "STRICT": {
            "LARGE": strict_large_env_baseline,
            "MEDIUM": strict_medium_env_baseline,
            "SMALL": strict_small_env_baseline,
        },
        "RELAXED": {
            "LARGE": relaxed_large_env_baseline,
            "MEDIUM": relaxed_medium_env_baseline,
            "SMALL": relaxed_small_env_baseline,
        },
    }

    test_case = test_cases[env_type][env_size]
    test_case.deadline = deadline
    test_case.method = method

    return test_case


def parse_run_config(run_config):
    timestamp = int(time.time())
    run_config["optimizer_configs"]["output_dir"] = run_config["optimizer_configs"]["output_dir"].format(
        TIME=str(timestamp),
        DEADLINE=run_config["optimizer_configs"]["deadline"],
        ENV_TYPE=run_config["sys_arch"]["env_type"],
        METHOD=run_config["optimizer_configs"]["method"],
        METHOD_TYPE=run_config["optimizer_configs"]["method_type"],
    )
    return run_config


if __name__ == "__main__":
    args = parse_arguments()
    env_type = args.env_type
    env_size = args.env_size
    deadline = args.deadline
    method = args.method

    timestamp = int(time.time())

    test_case = load_test_case(env_type, env_size, deadline, method)

    preset_deadlines = {}
    run_config = parse_run_config(test_case.run_configs)

    runner = Runner(
        CONFIG,
        run_config["sys_arch"]["env_type"],
        run_config["optimizer_configs"]["deadline"]
    )
    runner.initialize_sys_arch(run_config["sys_arch"])
    runner.run(run_config, preset_deadline=0.0)
