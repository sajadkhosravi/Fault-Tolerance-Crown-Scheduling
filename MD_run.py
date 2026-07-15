from data.configs.optimizer_config import CONFIG
from data.test_cases.MD.iterative_failure.medium_strict_env import MDTestCase as IterativeStrictMediumMDTestCase
from data.test_cases.MD.primary_backup_two_steps.medium_strict_env import MDTestCase as PBTSStrictMediumMDTestCase
from data.test_cases.MD.primary_backup_one_step.medium_strict_env import MDTestCase as PBOSStrictMediumMDTestCase
from data.test_cases.MD.primary_backup_two_steps.medium_relaxed_env import MDTestCase as PBTSRelaxedMediumMDTestCase
from data.test_cases.MD.primary_backup_one_step.medium_relaxed_env import MDTestCase as PBOSRelaxedMediumMDTestCase
from data.test_cases.MD.iterative_failure.medium_relaxed_env import MDTestCase as IterativeRelaxedMediumMDTestCase
from src.optimizer.optimizer_enums import Algorithm, EnvironmentSize, EnvironmentType, MappingLevel, Method
from src.runner import Runner

import time
import argparse
import logging

def validate_arguments(args):
    if args.method_type == "ITERATIVE_FAILURE" and args.backup != 0:
        logging.warning("WARNING: For ITERATIVE_FAILURE method, backup must be 0. Setting backup to 0.")
        args.backup = 0
    return args

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Run MD experiments with specified configuration parameters."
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
                "MEDIUM": IterativeStrictMediumMDTestCase,
            },
            "RELAXED": {
                "MEDIUM": IterativeRelaxedMediumMDTestCase,
            }
        },
        "PRIMARY_BACKUP_TWO_STEPS": {
            "STRICT": {
                "MEDIUM": PBTSStrictMediumMDTestCase,
            },
            "RELAXED": {
                "MEDIUM": PBTSRelaxedMediumMDTestCase,
            }
        },
        "PRIMARY_BACKUP_ONE_STEP": {
            "STRICT": {
                "MEDIUM": PBOSStrictMediumMDTestCase,
            },
            "RELAXED": {
                "MEDIUM": PBOSRelaxedMediumMDTestCase,
            }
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
        run_config["optimizer_configs"]["deadline"],
    )
    runner.initialize_sys_arch(run_config["sys_arch"], True)
    runner.run(run_config, preset_deadline=0.0, large_constant=1000) # Choosing smaller constant value because of having smaller workload values.
