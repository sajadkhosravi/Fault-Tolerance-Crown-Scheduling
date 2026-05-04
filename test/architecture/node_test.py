import sys
import os
from src.component.architecture.node import Node

computation_resources = {
    # Raspberry Pi zero 2W
    "DEVICE": {
        "type": "RPZero2W",
        "powers": {
            "MEMORY": [0.2171, 0.2509, 0.2933, 0.3252, 0.3646],
            "BRANCH": [0.1432, 0.1847, 0.2157, 0.2521, 0.2942],
            "FMULT": [0.1871, 0.2264, 0.2707, 0.3167, 0.3677],
            "SIMD": [0.1109, 0.1435, 0.1781, 0.2074, 0.2437],
            "TRANSFER": [0.0, 0.0, 0.0, 0.0, 0.0],
            # "BASE": [1.1459],
            "BASE": [0.0000000000001],
        },
        "execution_time_multipliers": {
            "MEMORY": 0.0807,
            "BRANCH": 0.0478,
            "FMULT": 1.3447,
            "SIMD": 0.1752,
            "TRANSFER": 1.0
        },
        "frequencies": [0.6, 0.7, 0.8, 0.9, 1.0],
        "cores": 4,
        "crown_layers": [1, 2, 4],
        "dvfs_islands": [[1, 2, 3, 4]]
    },

    # Raspberry Pi 5 Model B
    "EDGE": {
        "type": "RP5",
        "powers": {
            "MEMORY": [0.3254, 0.4468, 0.4802, 0.5834, 0.6084, 0.6408, 0.7001, 0.7871, 0.8712, 0.9560],
            "BRANCH": [0.1192, 0.1933, 0.2388, 0.3076, 0.3023, 0.3599, 0.4170, 0.4861, 0.5590, 0.6389],
            "FMULT": [0.2192, 0.3113, 0.3687, 0.4316, 0.4588, 0.5196, 0.5908, 0.6773, 0.7719, 0.8757],
            "SIMD": [0.2269, 0.3283, 0.3812, 0.4560, 0.4769, 0.5526, 0.6135, 0.7112, 0.8025, 0.9147],
            "TRANSFER": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            # "BASE": [3.5164],
            "BASE": [0.0000000000001],
        },
        "execution_time_multipliers": {
            "MEMORY": 0.1600,
            "BRANCH": 0.1021,
            "FMULT": 3.1515,
            "SIMD": 0.9044,
            "TRANSFER": 1.0,
        },
        "frequencies": [1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4],
        "failure_rate": 0.05,
        "cores": 6,
        "crown_layers": [1, 3, 6],
        "dvfs_islands": [[1, 2, 3, 4], [5, 6]]
    },

    # Intel Xeon Silver 4309Y (Ice Lake)
    "CLOUD": {
        "type": "Xeon",
        "powers": {
            "MEMORY": [0.6308, 0.8179, 1.0597, 1.4009, 1.8723, 2.9005, 2.7326, 3.4297, 4.6080, 4.8275, 4.5440,
                       5.3327, 6.4054,
                       6.9846, 6.9005, 9.0073],
            "BRANCH": [0.3266, 0.4244, 0.5702, 0.6721, 0.7790, 0.9654, 1.0632, 1.1859, 1.4400, 1.5516, 1.8208,
                       2.0846, 2.2540,
                       2.4113, 2.8502, 8.4868],
            "FMULT": [0.3037, 0.3486, 0.5118, 0.5897, 0.6615, 0.8555, 0.9619, 1.0521, 1.2470, 1.3783, 1.6631,
                      1.9064, 2.0144,
                      2.1491, 2.5709, 8.1846],
            "SIMD": [0.4794, 0.5967, 0.7912, 0.9217, 1.0614, 1.3074, 1.4350, 1.5951, 1.9256, 2.0816, 2.3681,
                     2.7218,
                     2.9341,
                     3.1431, 3.7330, 9.4239],
            "TRANSFER": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            # "BASE": [73.4748],
            "BASE": [0.0000000000001],
        },
        "execution_time_multipliers": {
            "MEMORY": 1.0,
            "BRANCH": 1.0,
            "FMULT": 1.0,
            "SIMD": 1.0,
            "TRANSFER": 1.0,
        },
        "frequencies": [0.8, 0.9, 1.1, 1.2, 1.3, 1.5, 1.6, 1.7, 1.9, 2.0, 2.1, 2.3, 2.4, 2.5, 2.7, 2.8],
        "cores": 12,
        "crown_layers": [1, 2, 6, 12],
        "dvfs_islands": []
    },
}

def create_node(layer="EDGE"):
    spec = computation_resources[layer]
    return Node(n_id=1, name="test_" + layer, layer=layer, layer_idx=0, spec=spec, symmetric_level=1)


def test_get_groups_device():
    node = create_node("DEVICE")
    assert node.get_groups(1) == [1, 2, 4]
    assert node.get_groups(2) == [1, 2, 5]
    assert node.get_groups(3) == [1, 3, 6]
    assert node.get_groups(4) == [1, 3, 7]

def test_get_groups_edge():
    node = create_node("EDGE")
    assert node.get_groups(1) == [1, 2, 5]
    assert node.get_groups(2) == [1, 2, 6]
    assert node.get_groups(3) == [1, 3, 7]
    assert node.get_groups(4) == [1, 3, 8]
    assert node.get_groups(5) == [1, 4, 9]
    assert node.get_groups(6) == [1, 4, 10]

def test_get_groups_cloud():
    node = create_node("CLOUD")
    assert node.get_groups(1)  == [1, 2, 4, 10]
    assert node.get_groups(2)  == [1, 2, 4, 11]
    assert node.get_groups(3)  == [1, 2, 5, 12]
    assert node.get_groups(4)  == [1, 2, 5, 13]
    assert node.get_groups(5)  == [1, 2, 6, 14]
    assert node.get_groups(6)  == [1, 2, 6, 15]
    assert node.get_groups(7)  == [1, 3, 7, 16]
    assert node.get_groups(8)  == [1, 3, 7, 17]
    assert node.get_groups(9)  == [1, 3, 8, 18]
    assert node.get_groups(10)  == [1, 3, 8, 19]
    assert node.get_groups(11) == [1, 3, 9, 20]
    assert node.get_groups(12) == [1, 3, 9, 21]


# --- get_group_width ---

def test_get_group_width_device():
    node = create_node("DEVICE")
    assert node.get_group_width(1) == 4
    assert node.get_group_width(2) == 2
    assert node.get_group_width(3) == 2
    assert node.get_group_width(4) == 1
    assert node.get_group_width(5) == 1
    assert node.get_group_width(6) == 1
    assert node.get_group_width(7) == 1

def test_get_group_width_edge():
    node = create_node("EDGE")
    assert node.get_group_width(1)  == 6
    assert node.get_group_width(2)  == 2
    assert node.get_group_width(3)  == 2
    assert node.get_group_width(4)  == 2
    assert node.get_group_width(5)  == 1
    assert node.get_group_width(6)  == 1
    assert node.get_group_width(7)  == 1
    assert node.get_group_width(8)  == 1
    assert node.get_group_width(9)  == 1
    assert node.get_group_width(10) == 1

def test_get_group_width_cloud():
    node = create_node("CLOUD")
    assert node.get_group_width(1)  == 12
    assert node.get_group_width(2)  == 6
    assert node.get_group_width(3)  == 6
    assert node.get_group_width(4)  == 2
    assert node.get_group_width(5)  == 2
    assert node.get_group_width(6)  == 2
    assert node.get_group_width(7)  == 2
    assert node.get_group_width(8)  == 2
    assert node.get_group_width(9)  == 2
    assert node.get_group_width(10) == 1
    assert node.get_group_width(11) == 1
    assert node.get_group_width(12) == 1
    assert node.get_group_width(13) == 1
    assert node.get_group_width(14) == 1
    assert node.get_group_width(15) == 1
    assert node.get_group_width(16) == 1
    assert node.get_group_width(17) == 1
    assert node.get_group_width(18) == 1
    assert node.get_group_width(19) == 1
    assert node.get_group_width(20) == 1
    assert node.get_group_width(21) == 1


# --- get_groups_with_specific_width ---

def test_get_groups_with_specific_width_device():
    node = create_node("DEVICE")
    assert node.get_groups_with_specific_width(4) == [1]
    assert node.get_groups_with_specific_width(2) == [2, 3]
    assert node.get_groups_with_specific_width(1) == [4, 5, 6, 7]

def test_get_groups_with_specific_width_edge():
    node = create_node("EDGE")
    assert node.get_groups_with_specific_width(6) == [1]
    assert node.get_groups_with_specific_width(2) == [2, 3, 4]
    assert node.get_groups_with_specific_width(1) == [5, 6, 7, 8, 9, 10]

def test_get_groups_with_specific_width_cloud():
    node = create_node("CLOUD")
    assert node.get_groups_with_specific_width(12) == [1]
    assert node.get_groups_with_specific_width(6)  == [2, 3]
    assert node.get_groups_with_specific_width(2)  == [4, 5, 6, 7, 8, 9]
    assert node.get_groups_with_specific_width(1)  == [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]


# --- get_parent_core_groups ---

def test_get_parent_core_groups_device():
    node = create_node("DEVICE")
    assert node.get_parent_core_groups(1) == []
    assert node.get_parent_core_groups(2) == [1]
    assert node.get_parent_core_groups(3) == [1]
    assert node.get_parent_core_groups(4) == [1, 2]
    assert node.get_parent_core_groups(5) == [1, 2]
    assert node.get_parent_core_groups(6) == [1, 3]
    assert node.get_parent_core_groups(7) == [1, 3]

def test_get_parent_core_groups_edge():
    node = create_node("EDGE")
    assert node.get_parent_core_groups(1)  == []
    assert node.get_parent_core_groups(2)  == [1]
    assert node.get_parent_core_groups(3)  == [1]
    assert node.get_parent_core_groups(4)  == [1]
    assert node.get_parent_core_groups(5)  == [1, 2]
    assert node.get_parent_core_groups(6)  == [1, 2]
    assert node.get_parent_core_groups(7)  == [1, 3]
    assert node.get_parent_core_groups(8)  == [1, 3]
    assert node.get_parent_core_groups(9)  == [1, 4]
    assert node.get_parent_core_groups(10) == [1, 4]

def test_get_parent_core_groups_cloud():
    node = create_node("CLOUD")
    assert node.get_parent_core_groups(1)  == []
    assert node.get_parent_core_groups(2)  == [1]
    assert node.get_parent_core_groups(3)  == [1]
    assert node.get_parent_core_groups(4)  == [1, 2]
    assert node.get_parent_core_groups(5)  == [1, 2]
    assert node.get_parent_core_groups(6)  == [1, 2]
    assert node.get_parent_core_groups(7)  == [1, 3]
    assert node.get_parent_core_groups(8)  == [1, 3]
    assert node.get_parent_core_groups(9)  == [1, 3]
    assert node.get_parent_core_groups(10) == [1, 2, 4]
    assert node.get_parent_core_groups(11) == [1, 2, 4]
    assert node.get_parent_core_groups(12) == [1, 2, 5]
    assert node.get_parent_core_groups(13) == [1, 2, 5]
    assert node.get_parent_core_groups(14) == [1, 2, 6]
    assert node.get_parent_core_groups(15) == [1, 2, 6]
    assert node.get_parent_core_groups(16) == [1, 3, 7]
    assert node.get_parent_core_groups(17) == [1, 3, 7]
    assert node.get_parent_core_groups(18) == [1, 3, 8]
    assert node.get_parent_core_groups(19) == [1, 3, 8]
    assert node.get_parent_core_groups(20) == [1, 3, 9]
    assert node.get_parent_core_groups(21) == [1, 3, 9]


# --- get_child_core_groups ---

def test_get_child_core_groups_device():
    node = create_node("DEVICE")
    assert node.get_child_core_groups(1) == [2, 3, 4, 5, 6, 7]
    assert node.get_child_core_groups(2) == [4, 5]
    assert node.get_child_core_groups(3) == [6, 7]
    assert node.get_child_core_groups(4) == []

def test_get_child_core_groups_edge():
    node = create_node("EDGE")
    assert node.get_child_core_groups(1) == [2, 3, 4, 5, 6, 7, 8, 9, 10]
    assert node.get_child_core_groups(2) == [5, 6]
    assert node.get_child_core_groups(3) == [7, 8]
    assert node.get_child_core_groups(4) == [9, 10]
    assert node.get_child_core_groups(5) == []

def test_get_child_core_groups_cloud():
    node = create_node("CLOUD")
    assert node.get_child_core_groups(1) == [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]
    assert node.get_child_core_groups(2) == [4, 5, 6, 10, 11, 12, 13, 14, 15]
    assert node.get_child_core_groups(3) == [7, 8, 9, 16, 17, 18, 19, 20, 21]
    assert node.get_child_core_groups(4) == [10, 11]
    assert node.get_child_core_groups(5) == [12, 13]
    assert node.get_child_core_groups(6) == [14, 15]
    assert node.get_child_core_groups(7) == [16, 17]
    assert node.get_child_core_groups(8) == [18, 19]
    assert node.get_child_core_groups(9) == [20, 21]
    assert node.get_child_core_groups(10) == []

def test_get_group_islands():
    node = create_node("DEVICE")
    assert node.groups_with_same_dvfs_island() == [[1, 2, 3, 4, 5, 6, 7]]

    node = create_node("EDGE")
    assert node.groups_with_same_dvfs_island() == [[2, 3, 5, 6, 7, 8], [4, 9, 10]]

    node = create_node("CLOUD")
    assert node.groups_with_same_dvfs_island() == []