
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
    ITERATIVE_FAILURE = "ITERATIVE_FAILURE"
    PRIMARY_BACKUP_TWO_STEPS = "PRIMARY_BACKUP_TWO_STEPS"
    PRIMARY_BACKUP_ONE_STEP = "PRIMARY_BACKUP_ONE_STEP"
    PRIMARY_BACKUP_BUDDY_NODE_DEADLINE = "PRIMARY_BACKUP_BUDDY_NODE_DEADLINE"
    PRIMARY_BACKUP_BUDDY_NODE_CORE = "PRIMARY_BACKUP_BUDDY_NODE_CORE"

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

class TaskStatus(Enum):
    ACTIVE = "ACTIVE"
    DEACTIVATED = "DEACTIVATED"
    FAILED = "FAILED"

class RandomTaskGraphSize(Enum):
    SMALL = "SMALL"
    MEDIUM = "MEDIUM"
    LARGE = "LARGE"