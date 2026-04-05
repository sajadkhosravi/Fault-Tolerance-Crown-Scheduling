from data.test_cases.test_case import TestCase


class SDETestCase(TestCase):
    def __init__(self, deadline, method, method_type, backup, timestamp, preserve_mapping_level):
        id = "sde_small_env_baseline"
        data_path = "./data/workflows/SDE/"
        env_type = "STRICT"
        size = "SMALL"
        output_dir = "./output/SDE/{DEADLINE}/{SIZE}/{ENV_TYPE}_{METHOD}/{METHOD_TYPE}/{TIME}/"
        super().__init__(
            id,
            data_path,
            env_type,
            size,
            deadline,
            method,
            method_type,
            backup,
            output_dir,
            timestamp,
            preserve_mapping_level
        )

    def get_sys_arch(self):
        return {
            "env_type": self.env_type,
            "nodes": {
                "CLOUD": {"count": 1, "type": "ADD"},
                "EDGE": {"count": 2, "type": "ADD"},
                "DEVICE": {"count": 8, "type": "ADD"},
            },
            "links": [
                # EDGE -> CLOUD
                ("E0", "C0"),
                ("E1", "C0"),
                # DEVICE -> EDGE
                ("D0", "E0"),
                ("D1", "E0"),
                ("D2", "E0"),
                ("D3", "E0"),
                ("D4", "E0"),
                ("D5", "E0"),
                ("D6", "E0"),
                ("D7", "E0"),
                ("D0", "E1"),
                ("D1", "E1"),
                ("D2", "E1"),
                ("D3", "E1"),
                ("D4", "E1"),
                ("D5", "E1"),
                ("D6", "E1"),
                ("D7", "E1"),
            ],
        }

    def get_steps(self):
        return [
            {
                "name": "FAULT_FREE",
                "task_graph": [
                    {
                        "path": self.data_path + "hautalatg_1_SDE_4_cameras.graphml",
                        "instances": 2,
                    },
                ],
            },
            {
                "name": "NODE_1_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 0, "type": "FAILED"}],
                    },
                },
            },
            {
                "name": "NODE_2_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 1, "type": "FAILED"}],
                    },
                },
            },
        ]
