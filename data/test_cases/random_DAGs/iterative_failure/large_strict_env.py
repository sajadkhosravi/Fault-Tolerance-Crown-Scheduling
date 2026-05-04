from data.test_cases.test_case import TestCase


class RDTestCase(TestCase):
    def __init__(self, deadline, method, method_type, backup, timestamp, preserve_mapping_level, tg_type, tg_size, tg_instance_id):
        id = "rd_large_env_baseline"
        data_path = "./data/workflows/{GRAPH_TYPE}/{GRAPH_SIZE}/".format(GRAPH_TYPE=tg_type, GRAPH_SIZE=tg_size)
        env_type = "STRICT"
        size = "LARGE"
        output_dir = "./output/{GRAPH_TYPE}/{GRAPH_SIZE}/{DEADLINE}/{SIZE}/{ENV_TYPE}_{METHOD}/{METHOD_TYPE}/{TIME}/graph_{G_ID}/"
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

        self.graph_type = tg_type
        self.graph_size = tg_size
        self.graph_instance_id = tg_instance_id

    def get_optimizer_configs(self):
        return {
            "method_type": self.method_type,
            "method": self.method,
            "deadline": self.deadline,
            "output_dir": self.output_dir.format(
                SIZE=self.size,
                ENV_TYPE=self.env_type,
                METHOD_TYPE=self.method_type,
                DEADLINE=self.deadline,
                METHOD=self.method,
                TIME=self.time,
                GRAPH_TYPE=self.graph_type,
                GRAPH_SIZE=self.graph_size,
                G_ID=self.graph_instance_id
            ),
            "backup": self.backup,
            "preserve_mapping_level": self.preserve_mapping_level,
        }

    def get_sys_arch(self):
        return {
            "env_type": self.env_type,
            "nodes": {
                "CLOUD": {"count": 1, "type": "ADD"},
                "EDGE": {"count": 9, "type": "ADD"},
                "DEVICE": {"count": 18, "type": "ADD"},
            },
            "links": [
                # EDGE -> CLOUD
                ("E0", "C0"),
                ("E1", "C0"),
                ("E2", "C0"),
                ("E3", "C0"),
                ("E4", "C0"),
                ("E5", "C0"),
                ("E6", "C0"),
                ("E7", "C0"),
                ("E8", "C0"),

                # DEVICE -> EDGE
                ("D0", "E0"),
                ("D1", "E0"),
                ("D2", "E0"),
                ("D3", "E0"),
                ("D6", "E0"),
                ("D7", "E0"),
                
                ("D0", "E1"),
                ("D1", "E1"),
                ("D2", "E1"),
                ("D3", "E1"),
                ("D4", "E1"),
                ("D5", "E1"),
                ("D8", "E1"),
                ("D9", "E1"),

                ("D2", "E2"),
                ("D3", "E2"),
                ("D4", "E2"),
                ("D5", "E2"),
                ("D10", "E2"),
                ("D11", "E2"),


                ("D0", "E3"),
                ("D1", "E3"),
                ("D6", "E3"),
                ("D7", "E3"),
                ("D8", "E3"),
                ("D9", "E3"),
                ("D12", "E3"),
                ("D13", "E3"),

                ("D2", "E4"),
                ("D3", "E4"),
                ("D6", "E4"),
                ("D7", "E4"),
                ("D8", "E4"),
                ("D9", "E4"),
                ("D10", "E4"),
                ("D11", "E4"),
                ("D14", "E4"),
                ("D15", "E4"),
                
                ("D4", "E5"),
                ("D5", "E5"),
                ("D8", "E5"),
                ("D9", "E5"),
                ("D10", "E5"),
                ("D11", "E5"),
                ("D16", "E5"),
                ("D17", "E5"),


                ("D6", "E6"),
                ("D7", "E6"),
                ("D12", "E6"),
                ("D13", "E6"),
                ("D14", "E6"),
                ("D15", "E6"),

                ("D8", "E7"),
                ("D9", "E7"),
                ("D12", "E7"),
                ("D13", "E7"),
                ("D14", "E7"),
                ("D15", "E7"),
                ("D16", "E7"),
                ("D17", "E7"),

                ("D10", "E8"),
                ("D11", "E8"),
                ("D14", "E8"),
                ("D15", "E8"),
                ("D16", "E8"),
                ("D17", "E8"),
            ],
        }

    def get_steps(self):
        return [
            {
                "name": "FAULT_FREE",
                "task_graph": [
                    {
                        "path": self.data_path + "{GRAPH_SIZE}_graph_{G_ID}.graphml".format(G_ID=self.graph_instance_id, GRAPH_SIZE=self.graph_size),
                        "instances": 1 if self.graph_type == "random" else 18,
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
            {
                "name": "NODE_3_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 2, "type": "FAILED"}],
                    },
                },
            },
            {
                "name": "NODE_4_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 3, "type": "FAILED"}],
                    },
                },
            },
            {
                "name": "NODE_5_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 4, "type": "FAILED"}],
                    },
                },
            },
            {
                "name": "NODE_6_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 5, "type": "FAILED"}],
                    },
                },
            },
            {
                "name": "NODE_7_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 6, "type": "FAILED"}],
                    },
                },
            },
            {
                "name": "NODE_8_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 7, "type": "FAILED"}],
                    },
                },
            },
            {
                "name": "NODE_9_FAILURE",
                "sys_arch": {
                    "nodes": {
                        "EDGE": [{"id": 8, "type": "FAILED"}],
                    },
                },
            },
        ]
