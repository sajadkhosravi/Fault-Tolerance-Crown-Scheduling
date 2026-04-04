from data.configs.optimizer_config import CONFIG
from data.test_cases.SDE.iterative_failure.small_strict_env import SDETestCase as StrictSmallSDETestCase
from data.test_cases.SDE.iterative_failure.medium_strict_env import SDETestCase as StrictMediumSDETestCase
from data.test_cases.SDE.iterative_failure.large_strict_env import SDETestCase as StrictLargeSDETestCase
from data.test_cases.SDE.iterative_failure.small_relaxed_env import SDETestCase as RelaxedSmallSDETestCase
from data.test_cases.SDE.iterative_failure.medium_relaxed_env import SDETestCase as RelaxedMediumSDETestCase
from data.test_cases.SDE.iterative_failure.large_relaxed_env import SDETestCase as RelaxedLargeSDETestCase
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
    parser.add_argument("method_type", choices=[
                        "ITERATIVE_FAILURE"], help="Optimization method type")
    parser.add_argument(
        "backup", type=int, default=0, choices=range(0, 2), help="Backup per task"
    )
    return parser.parse_args()


def load_test_case(env_type, env_size, deadline, method, method_type, backup=0):
    test_cases = {
        "STRICT": {
            "LARGE": StrictLargeSDETestCase,
            "MEDIUM": StrictMediumSDETestCase,
            "SMALL": StrictSmallSDETestCase,
        },
        "RELAXED": {
            "LARGE": RelaxedLargeSDETestCase,
            "MEDIUM": RelaxedMediumSDETestCase,
            "SMALL": RelaxedSmallSDETestCase,
        },
    }

    test_case = test_cases[env_type][env_size](deadline, method, method_type, backup, int(time.time()))

    return test_case


def parse_run_config(run_config, deadline):
    timestamp = int(time.time())
    run_config["optimizer_configs"]["output_dir"] = run_config["optimizer_configs"]["output_dir"].format(
        TIME=str(timestamp)
    )
    return run_config


if __name__ == "__main__":
    args = parse_arguments()
    env_type = args.env_type
    env_size = args.env_size
    deadline = args.deadline
    method = args.method
    method_type = args.method_type
    backup = args.backup

    timestamp = int(time.time())

    test_case = load_test_case(env_type, env_size, deadline, method, method_type, backup)

    preset_deadlines = {}
    run_config = test_case.get_run_config()
    runner = Runner(
        CONFIG,
        run_config["sys_arch"]["env_type"],
        run_config["optimizer_configs"]["deadline"]
    )
    runner.initialize_sys_arch(run_config["sys_arch"])
    runner.run(run_config, preset_deadline=0.0)
