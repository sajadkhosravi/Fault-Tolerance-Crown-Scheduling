from data.configs.optimizer_config import CONFIG
from data.test_cases.random_DAGs.iterative_failure.small_strict_env import RDTestCase as IterativeStrictSmallRDTestCase
from data.test_cases.random_DAGs.iterative_failure.medium_strict_env import RDTestCase as IterativeStrictMediumRDTestCase
from data.test_cases.random_DAGs.iterative_failure.large_strict_env import RDTestCase as IterativeStrictLargeRDTestCase
from data.test_cases.random_DAGs.iterative_failure.small_relaxed_env import RDTestCase as IterativeRelaxedSmallRDTestCase
from data.test_cases.random_DAGs.iterative_failure.medium_relaxed_env import RDTestCase as IterativeRelaxedMediumRDTestCase
from data.test_cases.random_DAGs.iterative_failure.large_relaxed_env import RDTestCase as IterativeRelaxedLargeRDTestCase
from data.test_cases.random_DAGs.primary_backup_two_steps.small_strict_env import RDTestCase as PBTSStrictSmallRDTestCase
from data.test_cases.random_DAGs.primary_backup_two_steps.medium_strict_env import RDTestCase as PBTSStrictMediumRDTestCase
from data.test_cases.random_DAGs.primary_backup_two_steps.large_strict_env import RDTestCase as PBTSStrictLargeRDTestCase
from data.test_cases.random_DAGs.primary_backup_two_steps.small_relaxed_env import RDTestCase as PBTSRelaxedSmallRDTestCase
from data.test_cases.random_DAGs.primary_backup_two_steps.medium_relaxed_env import RDTestCase as PBTSRelaxedMediumRDTestCase
from data.test_cases.random_DAGs.primary_backup_two_steps.large_relaxed_env import RDTestCase as PBTSRelaxedLargeRDTestCase
from data.test_cases.random_DAGs.primary_backup_one_step.small_strict_env import RDTestCase as PBOSStrictSmallRDTestCase
from data.test_cases.random_DAGs.primary_backup_one_step.medium_strict_env import RDTestCase as PBOSStrictMediumRDTestCase
from data.test_cases.random_DAGs.primary_backup_one_step.large_strict_env import RDTestCase as PBOSStrictLargeRDTestCase
from data.test_cases.random_DAGs.primary_backup_one_step.small_relaxed_env import RDTestCase as PBOSRelaxedSmallRDTestCase
from data.test_cases.random_DAGs.primary_backup_one_step.medium_relaxed_env import RDTestCase as PBOSRelaxedMediumRDTestCase
from data.test_cases.random_DAGs.primary_backup_one_step.large_relaxed_env import RDTestCase as PBOSRelaxedLargeRDTestCase
from data.test_cases.random_DAGs.buddy_node.small_strict_env import RDTestCase as BNStrictSmallRDTestCase
from data.test_cases.random_DAGs.buddy_node.medium_strict_env import RDTestCase as BNStrictMediumRDTestCase
from data.test_cases.random_DAGs.buddy_node.large_strict_env import RDTestCase as BNStrictLargeRDTestCase
from data.test_cases.random_DAGs.buddy_node.small_relaxed_env import RDTestCase as BNRelaxedSmallRDTestCase
from data.test_cases.random_DAGs.buddy_node.medium_relaxed_env import RDTestCase as BNRelaxedMediumRDTestCase
from data.test_cases.random_DAGs.buddy_node.large_relaxed_env import RDTestCase as BNRelaxedLargeRDTestCase
from src.optimizer.optimizer_enums import RandomTaskGraphSize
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
    parser.add_argument("graph_type", choices=["RANDOM", "RANDOM_TREE"], help="Type of random task graph")
    parser.add_argument("graph_size", choices=[size.value for size in RandomTaskGraphSize], help="Size of the random task graph")
    parser.add_argument("instances_id_from", type=int, default=1, help="Starting index of test instances to run")
    parser.add_argument("instances_id_to", type=int, default=10, help="Ending index of test instances to run")
    args = parser.parse_args()
    return validate_arguments(args)


def load_test_case(env_type, env_size, deadline, method, method_type, backup=0, preserve_mapping_level=MappingLevel.DISABLED, graph_type="RANDOM", task_graph_size=RandomTaskGraphSize.MEDIUM, instance_id=0):
    test_cases = {
        "ITERATIVE_FAILURE": {
            "STRICT": {
                "LARGE": IterativeStrictLargeRDTestCase,
                "MEDIUM": IterativeStrictMediumRDTestCase,
                "SMALL": IterativeStrictSmallRDTestCase,
            },
            "RELAXED": {
                "LARGE": IterativeRelaxedLargeRDTestCase,
                "MEDIUM": IterativeRelaxedMediumRDTestCase,
                "SMALL": IterativeRelaxedSmallRDTestCase,
            },
        },
        "PRIMARY_BACKUP_TWO_STEPS": {
            "STRICT": {
                "LARGE": PBTSStrictLargeRDTestCase,
                "MEDIUM": PBTSStrictMediumRDTestCase,
                "SMALL": PBTSStrictSmallRDTestCase,
            },
            "RELAXED": {
                "LARGE": PBTSRelaxedLargeRDTestCase,
                "MEDIUM": PBTSRelaxedMediumRDTestCase,
                "SMALL": PBTSRelaxedSmallRDTestCase,
            },
        },
        "PRIMARY_BACKUP_ONE_STEP": {
            "STRICT": {
                "LARGE": PBOSStrictLargeRDTestCase,
                "MEDIUM": PBOSStrictMediumRDTestCase,
                "SMALL": PBOSStrictSmallRDTestCase,
            },
            "RELAXED": {
                "LARGE": PBOSRelaxedLargeRDTestCase,
                "MEDIUM": PBOSRelaxedMediumRDTestCase,
                "SMALL": PBOSRelaxedSmallRDTestCase,
            },
        },
        "PRIMARY_BACKUP_BUDDY_NODE_DEADLINE": {
            "STRICT": {
                "LARGE": BNStrictLargeRDTestCase,
                "MEDIUM": BNStrictMediumRDTestCase,
                "SMALL": BNStrictSmallRDTestCase,
            },
            "RELAXED": {
                "LARGE": BNRelaxedLargeRDTestCase,
                "MEDIUM": BNRelaxedMediumRDTestCase,
                "SMALL": BNRelaxedSmallRDTestCase,
            },
        },
        "PRIMARY_BACKUP_BUDDY_NODE_CORE": {
            "STRICT": {
                "LARGE": BNStrictLargeRDTestCase,
                "MEDIUM": BNStrictMediumRDTestCase,
                "SMALL": BNStrictSmallRDTestCase,
            },
            "RELAXED": {
                "LARGE": BNRelaxedLargeRDTestCase,
                "MEDIUM": BNRelaxedMediumRDTestCase,
                "SMALL": BNRelaxedSmallRDTestCase,
            },
        },
    }

    test_case = test_cases[method_type][env_type][env_size](deadline, method, method_type, backup, int(time.time()), preserve_mapping_level, graph_type.lower(), task_graph_size.value.lower(), instance_id)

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
    graph_type = args.graph_type
    graph_size = RandomTaskGraphSize(args.graph_size)
    instances_id_from = args.instances_id_from
    instances_id_to = args.instances_id_to

    for i in range(instances_id_from, instances_id_to):
        timestamp = int(time.time())
        test_case = load_test_case(env_type, env_size, deadline, method, method_type, backup, preserve_mapping_level, graph_type, graph_size, i)

        preset_deadlines = {}
        run_config = test_case.get_run_config()

        runner = Runner(
            CONFIG,
            run_config["sys_arch"]["env_type"],
            run_config["optimizer_configs"]["deadline"]
        )
        runner.initialize_sys_arch(run_config["sys_arch"], True)
        runner.run(run_config, preset_deadline=0.0)
