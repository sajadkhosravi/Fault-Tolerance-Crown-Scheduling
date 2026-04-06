from .node_status import Status as NodeStatus
import math

class Node:
    def __init__(self, n_id=-1, name="", layer="", layer_idx=-1, spec=None, symmetric_level=1):
        self.id = n_id
        self.name = name
        self.type = spec["type"]
        self.layer = layer
        self.layer_idx = layer_idx
        self.failure_rate = spec["failure_rate"] if "failure_rate" in spec else 0.0
        self.status = NodeStatus.ON
        if layer == "CLOUD":
            if symmetric_level == 0 or spec["cores"] // symmetric_level < 1:
                self.cores = 1
            else:
                self.cores = spec["cores"] // symmetric_level
        else:
            self.cores = spec["cores"]
        self.powers = spec["powers"]
        self.execution_time_multipliers = spec["execution_time_multipliers"]
        self.frequencies = spec["frequencies"]

        self.num_core_groups = 2 * self.cores - 1

    def get_base_power(self):
        return self.powers["BASE"][0]

    def get_groups(self, proc):
        groups = []
        group = self.cores + proc - 1
        while group > 0:
            groups.append(group)
            group = group // 2
        groups.reverse()
        return groups

    # Computation of parallel efficiency as for Sanders Speck scheduler
    def par_eff(self, max_width, procs_alloc):
        R = 0.3
        if procs_alloc == 1:
            return 1.0
        if procs_alloc > 1 and procs_alloc <= max_width:
            return 1.0 - R * procs_alloc ** 2 / max_width ** 2
        return 0.000001

    def get_group_width(self, group):
        return self.cores / 2 ** math.floor(math.log(group, 2))

    def get_task_runtime(self, group, workload, max_width, task_type, freq_lvl):
        freq = self.frequencies[freq_lvl]
        procs_alloc = self.get_group_width(group)
        return (workload * self.execution_time_multipliers[task_type]) / (
                freq * procs_alloc * self.par_eff(max_width, procs_alloc))

    def get_task_energy(self, group, workload, max_width, task_type, freq_lvl):
        runtime = self.get_task_runtime(group, workload, max_width, task_type, freq_lvl)
        return runtime * self.powers[task_type][freq_lvl] * self.get_group_width(group)

    def get_groups_with_specific_width(self, width):
        if width > self.cores:
            return [1]
        pwr = math.floor(math.log(self.cores / width, 2))
        return [i for i in range(2 ** pwr, 2 ** (pwr + 1))]

    def get_parent_core_groups(self, core_group):
        core_groups = []
        while core_group > 1:
            res = core_group // 2
            core_groups.append(res)
            core_group = res

        return core_groups

    def get_child_core_groups(self, core_group):
        core_groups = []
        candidate = [core_group]
        while len(candidate) > 0:
            group_id = candidate.pop(0)
            if group_id * 2 < self.num_core_groups:
                res = group_id * 2
                core_groups.append(res)
                core_groups.append(res + 1)
                candidate.append(res)
                candidate.append(res + 1)

        return core_groups

    def get_required_energy_on_different_groups_and_frequencies(self, task):
        required_energy = {}
        for i in range(1, self.num_core_groups + 1):
            for k in range(len(self.frequencies)):
                required_energy[str(i) + "-" + str(k)] = self.get_task_energy(i,
                                                                              task.workload,
                                                                              task.max_width,
                                                                              task.type,
                                                                              k)
        return sorted(required_energy, key=lambda x: required_energy[x])