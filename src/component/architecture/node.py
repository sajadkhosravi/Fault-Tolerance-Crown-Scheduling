import sys

from .node_status import Status as NodeStatus
import pandas as pd

class Node:
    def __init__(self, n_id=-1, name="", layer="", layer_idx=-1, spec=None, symmetric_level=1, custom_run_time_data=pd.DataFrame(), custom_energy_data=pd.DataFrame()):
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
        self.disabled_frequencies = spec["disabled_frequencies"]
        self.crown_layers = spec["crown_layers"]
        self.dvfs_islands = spec["dvfs_islands"]

        self.num_core_groups = 0
        self.buddy = -1
        for crown_layer in self.crown_layers:
            self.num_core_groups += crown_layer

        self.custom_run_time_data = custom_run_time_data
        self.custom_energy_data = custom_energy_data

    def get_base_power(self):
        return self.powers["BASE"][0]

    def get_groups(self, proc):
        p_id = proc - 1
        result = []
        larger_groups = 0

        for group_count in self.crown_layers:
            width = self.cores // group_count
            group_index = p_id // width
            group_id = larger_groups + group_index + 1
            result.append(group_id)
            larger_groups += group_count

        return result

    # Computation of parallel efficiency as for Sanders Speck scheduler
    def par_eff(self, max_width, procs_alloc):
        R = 0.3
        if procs_alloc == 1:
            return 1.0
        if procs_alloc > 1 and procs_alloc <= max_width:
            return 1.0 - R * procs_alloc ** 2 / max_width ** 2
        return 0.000001

    def get_group_width(self, group):
        larger_groups = 0
        for layer_index, group_count in enumerate(self.crown_layers):
            larger_groups += group_count
            if group <= larger_groups:
                return self.cores // group_count
        return -1

    def get_task_runtime(self, group, workload, max_width, task_type, freq_lvl):
        if "md_" in task_type:
            return self.get_custom_task_runtime(group, task_type, freq_lvl)
        freq = self.frequencies[freq_lvl]
        procs_alloc = self.get_group_width(group)
        return (workload * self.execution_time_multipliers[task_type]) / (
                freq * procs_alloc * self.par_eff(max_width, procs_alloc))

    def get_custom_task_runtime(self, group, task_type, freq_lvl):
        if task_type == "md_camera" and self.layer != "DEVICE":
            return 10**8
        procs_alloc = self.get_group_width(group)
        time = self.custom_run_time_data[(task_type, procs_alloc, freq_lvl)]
        return time

    def get_task_energy(self, group, workload, max_width, task_type, freq_lvl):
        if "md_" in task_type:
            return self.get_custom_task_energy(group, task_type, freq_lvl)
        runtime = self.get_task_runtime(group, workload, max_width, task_type, freq_lvl)
        return runtime * self.powers[task_type][freq_lvl] * self.get_group_width(group)

    def get_custom_task_energy(self, group, task_type, freq_lvl):
        if task_type == "md_camera" and self.layer != "DEVICE":
            return 10**8
        power_per_core = self.custom_energy_data[(task_type, freq_lvl)]
        return power_per_core * self.get_group_width(group)

    def get_groups_with_specific_width(self, width):
        if width > self.cores:
            return [1]
        larger_groups = 0
        for group_count in self.crown_layers:
            layer_width = self.cores // group_count
            if layer_width == width:
                return list(range(larger_groups + 1, larger_groups + group_count + 1))
            larger_groups += group_count
        return []

    def get_core_group_layer_and_position (self, core_group):
        larger_groups = 0
        target_layer = -1
        position_in_layer = -1
        for layer_index, group_count in enumerate(self.crown_layers):
            larger_groups += group_count
            if core_group <= larger_groups:
                target_layer = layer_index
                position_in_layer = core_group - (larger_groups - group_count) - 1
                break
        return target_layer, position_in_layer

    def get_parent_core_groups(self, core_group):
        target_layer, position_in_layer = self.get_core_group_layer_and_position(core_group)

        if target_layer == 0:
            return []

        width = self.cores // self.crown_layers[target_layer]
        first_core = position_in_layer * width

        parents = []
        larger_groups = 0
        for layer_index in range(target_layer):
            group_count = self.crown_layers[layer_index]
            layer_width = self.cores // group_count
            group_index = first_core // layer_width
            parent_id = larger_groups + group_index + 1
            parents.append(parent_id)
            larger_groups += group_count

        return parents



    def get_child_core_groups(self, core_group):
        target_layer, position_in_layer = self.get_core_group_layer_and_position(core_group)

        if target_layer == len(self.crown_layers) - 1:
            return []

        width = self.cores // self.crown_layers[target_layer]
        first_core = position_in_layer * width
        last_core = first_core + width - 1

        children = []
        larger_groups = 0
        for layer_index in range(len(self.crown_layers)):
            group_count = self.crown_layers[layer_index]
            layer_width = self.cores // group_count
            larger_groups += group_count
            if layer_index <= target_layer:
                continue
            first_child_index = first_core // layer_width
            last_child_index = last_core // layer_width
            for group_index in range(first_child_index, last_child_index + 1):
                children.append(larger_groups - group_count + group_index + 1)

        return children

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

    def get_reserved_core_groups_for_buddy(self, is_buddy):
        half = self.cores // 2
        core_range = range(half, self.cores) if is_buddy else range(half)

        reserved_core_groups = set()
        for m in core_range:
            reserved_core_groups.update(self.get_groups(m))

        return reserved_core_groups

    def groups_with_same_dvfs_island(self):
        group_islands = []
        for island in self.dvfs_islands:
            groups = []
            for proc in island:
                groups.append(self.get_groups(proc))
            common = set(groups[0]).intersection(*groups[1:])
            result = [x for row in groups for x in row if x not in common]
            group_islands.append(sorted(set(result)))

        if len(group_islands) > 1:
            common = set.intersection(*[set(subarray) for subarray in group_islands])
            for i in range(len(group_islands)):
                group_islands[i] = sorted(list(set(group_islands[i]) - common))
        return group_islands

    def remove_disabled_frequencies(self):
        self.frequencies = list(set(self.frequencies) - set(self.disabled_frequencies))

    def get_highest_frequency_idx(self):
        return len(self.frequencies) - 1

    def get_lowest_frequency_idx(self):
        return 0

