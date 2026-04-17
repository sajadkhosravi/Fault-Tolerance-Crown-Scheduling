from data.configs.optimizer_config import CONFIG
from data.test_cases.SDE.iterative_failure.small_strict_env import SDETestCase as IterativeStrictSmallSDETestCase
from data.test_cases.SDE.iterative_failure.medium_strict_env import SDETestCase as IterativeStrictMediumSDETestCase
from data.test_cases.SDE.iterative_failure.large_strict_env import SDETestCase as IterativeStrictLargeSDETestCase
from data.test_cases.SDE.iterative_failure.small_relaxed_env import SDETestCase as IterativeRelaxedSmallSDETestCase
from data.test_cases.SDE.iterative_failure.medium_relaxed_env import SDETestCase as IterativeRelaxedMediumSDETestCase
from data.test_cases.SDE.iterative_failure.large_relaxed_env import SDETestCase as IterativeRelaxedLargeSDETestCase
from data.test_cases.SDE.primary_backup_two_steps.small_strict_env import SDETestCase as PBTSStrictSmallSDETestCase
from data.test_cases.SDE.primary_backup_two_steps.medium_strict_env import SDETestCase as PBTSStrictMediumSDETestCase
from data.test_cases.SDE.primary_backup_two_steps.large_strict_env import SDETestCase as PBTSStrictLargeSDETestCase
from data.test_cases.SDE.primary_backup_two_steps.small_relaxed_env import SDETestCase as PBTSRelaxedSmallSDETestCase
from data.test_cases.SDE.primary_backup_two_steps.medium_relaxed_env import SDETestCase as PBTSRelaxedMediumSDETestCase
from data.test_cases.SDE.primary_backup_two_steps.large_relaxed_env import SDETestCase as PBTSRelaxedLargeSDETestCase
from data.test_cases.SDE.primary_backup_one_step.small_strict_env import SDETestCase as PBOSStrictSmallSDETestCase
from data.test_cases.SDE.primary_backup_one_step.medium_strict_env import SDETestCase as PBOSStrictMediumSDETestCase
from data.test_cases.SDE.primary_backup_one_step.large_strict_env import SDETestCase as PBOSStrictLargeSDETestCase
from data.test_cases.SDE.primary_backup_one_step.small_relaxed_env import SDETestCase as PBOSRelaxedSmallSDETestCase
from data.test_cases.SDE.primary_backup_one_step.medium_relaxed_env import SDETestCase as PBOSRelaxedMediumSDETestCase
from data.test_cases.SDE.primary_backup_one_step.large_relaxed_env import SDETestCase as PBOSRelaxedLargeSDETestCase
from data.test_cases.SDE.buddy_node.small_strict_env import SDETestCase as BNStrictSmallSDETestCase
from data.test_cases.SDE.buddy_node.medium_strict_env import SDETestCase as BNStrictMediumSDETestCase
from data.test_cases.SDE.buddy_node.large_strict_env import SDETestCase as BNStrictLargeSDETestCase
from data.test_cases.SDE.buddy_node.small_relaxed_env import SDETestCase as BNRelaxedSmallSDETestCase
from data.test_cases.SDE.buddy_node.medium_relaxed_env import SDETestCase as BNRelaxedMediumSDETestCase
from data.test_cases.SDE.buddy_node.large_relaxed_env import SDETestCase as BNRelaxedLargeSDETestCase
from src.optimizer.optimizer_enums import Algorithm, EnvironmentSize, EnvironmentType, MappingLevel, Method
from src.runner import Runner

import time
import sys
import argparse
import logging

def validate_arguments(args):
    if args.method_type == "ITERATIVE_FAILURE" and args.backup != 0:
        logging.warning("WARNING: For ITERATIVE_FAILURE method, backup must be 0. Setting backup to 0.")
        args.backup = 0
    return args

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Run SDE experiments with specified configuration parameters."
    )
    parser.add_argument(
        "env_type", choices=[env.value for env in EnvironmentType], help="Environment type"
    )
    parser.add_argument(
        "env_size", choices=[size.value for size in EnvironmentSize], help="Environment size"
    )
    parser.add_argument(
        "deadline",
        choices=CONFIG["deadline_coeff"].keys(),
        help="Deadline constraint type",
    )
    parser.add_argument("method", choices=[method.value for method in Algorithm], help="Optimization method")
    parser.add_argument("method_type", choices=[type.value for type in Method], help="Optimization method type")
    parser.add_argument(
        "backup", type=int, default=0, choices=range(0, 2), help="Backup per task"
    )
    parser.add_argument("preserve_mapping_level", default=MappingLevel.DISABLED, choices=[level.value for level in MappingLevel], help="Preserve mapping level, DEFAULT: DISABLED")
    args = parser.parse_args()
    return validate_arguments(args)


def load_test_case(env_type, env_size, deadline, method, method_type, backup=0, preserve_mapping_level=MappingLevel.DISABLED):
    test_cases = {
        "ITERATIVE_FAILURE": {
            "STRICT": {
                "LARGE": IterativeStrictLargeSDETestCase,
                "MEDIUM": IterativeStrictMediumSDETestCase,
                "SMALL": IterativeStrictSmallSDETestCase,
            },
            "RELAXED": {
                "LARGE": IterativeRelaxedLargeSDETestCase,
                "MEDIUM": IterativeRelaxedMediumSDETestCase,
                "SMALL": IterativeRelaxedSmallSDETestCase,
            },
        },
        "PRIMARY_BACKUP_TWO_STEPS": {
            "STRICT": {
                "LARGE": PBTSStrictLargeSDETestCase,
                "MEDIUM": PBTSStrictMediumSDETestCase,
                "SMALL": PBTSStrictSmallSDETestCase,
            },
            "RELAXED": {
                "LARGE": PBTSRelaxedLargeSDETestCase,
                "MEDIUM": PBTSRelaxedMediumSDETestCase,
                "SMALL": PBTSRelaxedSmallSDETestCase,
            },
        },
        "PRIMARY_BACKUP_ONE_STEP": {
            "STRICT": {
                "LARGE": PBOSStrictLargeSDETestCase,
                "MEDIUM": PBOSStrictMediumSDETestCase,
                "SMALL": PBOSStrictSmallSDETestCase,
            },
            "RELAXED": {
                "LARGE": PBOSRelaxedLargeSDETestCase,
                "MEDIUM": PBOSRelaxedMediumSDETestCase,
                "SMALL": PBOSRelaxedSmallSDETestCase,
            },
        },
        "PRIMARY_BACKUP_BUDDY_NODE_DEADLINE": {
            "STRICT": {
                "LARGE": BNStrictLargeSDETestCase,
                "MEDIUM": BNStrictMediumSDETestCase,
                "SMALL": BNStrictSmallSDETestCase,
            },
            "RELAXED": {
                "LARGE": BNRelaxedLargeSDETestCase,
                "MEDIUM": BNRelaxedMediumSDETestCase,
                "SMALL": BNRelaxedSmallSDETestCase,
            },
        },
        "PRIMARY_BACKUP_BUDDY_NODE_CORE": {
            "STRICT": {
                "LARGE": BNStrictLargeSDETestCase,
                "MEDIUM": BNStrictMediumSDETestCase,
                "SMALL": BNStrictSmallSDETestCase,
            },
            "RELAXED": {
                "LARGE": BNRelaxedLargeSDETestCase,
                "MEDIUM": BNRelaxedMediumSDETestCase,
                "SMALL": BNRelaxedSmallSDETestCase,
            },
        },
    }

    test_case = test_cases[method_type][env_type][env_size](deadline, method, method_type, backup, int(time.time()), preserve_mapping_level)

    return test_case


if __name__ == "__main__":
    args = parse_arguments()
    env_type = args.env_type
    env_size = args.env_size
    deadline = args.deadline
    method = args.method
    method_type = args.method_type
    backup = args.backup
    preserve_mapping_level = MappingLevel(args.preserve_mapping_level)

    timestamp = int(time.time())

    test_case = load_test_case(env_type, env_size, deadline, method, method_type, backup, preserve_mapping_level)

    preset_deadlines = {}
    run_config = test_case.get_run_config()
    runner = Runner(
        CONFIG,
        run_config["sys_arch"]["env_type"],
        run_config["optimizer_configs"]["deadline"]
    )
    runner.initialize_sys_arch(run_config["sys_arch"])
    runner.run(run_config, preset_deadline=0.0)
