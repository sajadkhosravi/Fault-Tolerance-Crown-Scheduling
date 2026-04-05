
from enum import Enum


class MappingLevel(Enum):
    DISABLED = "DISABLED"
    NODE = "NODE"
    CORE = "CORE"
    DVFS = "DVFS"

class Status(Enum):
    FEASIBLE = "feasible"
    INFEASIBLE = "infeasible"
    TIMEOUT = "timeout"


class Method(Enum):
    ITERATIVE_FAILURE = "iterative_failure"
    PRIMARY_BACKUP_TWO_STEP = "primary_backup_two_step"
    PRIMARY_BACKUP_ONE_STEP = "primary_backup_one_step"
    PRIMARY_BACKUP_BUDDY_NODES = "primary_backup_buddy_nodes"
    PRIMARY_BACKUP_BACKUP_NODE = "primary_backup_backup_node"

class Algorithm(Enum):
    ILP = "ILP"
    SAST = "SAST"

class EnvironmentType(Enum):
    STRICT = "STRICT"
    RELAXED = "RELAXED"

class EnvironmentSize(Enum):
    LARGE = "LARGE"
    MEDIUM = "MEDIUM"
    SMALL = "SMALL"