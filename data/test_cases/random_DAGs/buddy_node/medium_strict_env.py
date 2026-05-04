from data.test_cases.test_case import TestCase


class RDTestCase(TestCase):
    def __init__(self, deadline, method, method_type, backup, timestamp, preserve_mapping_level, tg_type, tg_size, tg_instance_id):
        id = "rd_medium_env_baseline"
        data_path = "./data/workflows/{GRAPH_TYPE}/{GRAPH_SIZE}/".format(GRAPH_TYPE=tg_type, GRAPH_SIZE=tg_size)
        env_type = "STRICT"
        size = "MEDIUM"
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
                "EDGE": {"count": 8, "type": "ADD"},
                "DEVICE": {"count": 8, "type": "ADD"},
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

                # DEVICE -> EDGE
                ("D0", "E0"),
                ("D1", "E0"),
                ("D2", "E0"),
                ("D3", "E0"),
                ("D4", "E0"),
                ("D5", "E0"),

                ("D0", "E1"),
                ("D1", "E1"),
                ("D2", "E1"),
                ("D3", "E1"),
                ("D4", "E1"),
                ("D5", "E1"),

                ("D0", "E2"),
                ("D1", "E2"),
                ("D2", "E2"),
                ("D3", "E2"),
                ("D6", "E2"),
                ("D7", "E2"),

                ("D0", "E3"),
                ("D1", "E3"),
                ("D2", "E3"),
                ("D3", "E3"),
                ("D6", "E3"),
                ("D7", "E3"),

                ("D0", "E4"),
                ("D1", "E4"),
                ("D4", "E4"),
                ("D5", "E4"),
                ("D6", "E4"),
                ("D7", "E4"),

                ("D0", "E5"),
                ("D1", "E5"),
                ("D4", "E5"),
                ("D5", "E5"),
                ("D6", "E5"),
                ("D7", "E5"),

                ("D2", "E6"),
                ("D3", "E6"),
                ("D4", "E6"),
                ("D5", "E6"),
                ("D6", "E6"),
                ("D7", "E6"),

                ("D2", "E7"),
                ("D3", "E7"),
                ("D4", "E7"),
                ("D5", "E7"),
                ("D6", "E7"),
                ("D7", "E7"),

            ],

            "buddy_nodes": [
                ("E0", "E1"),
                ("E2", "E3"),
                ("E4", "E5"),
                ("E6", "E7"),
            ],
        }

    def get_steps(self):
        return [
            {
                "name": "HALF_DEADLINE_OR_CORES",
                "task_graph": [
                    {
                        "path": self.data_path + "{GRAPH_SIZE}_graph_{G_ID}.graphml".format(G_ID=self.graph_instance_id, GRAPH_SIZE=self.graph_size),
                        "instances": 1 if self.graph_type == "random" else 8,
                    },
                ],
            },
            {
                "name": "FAULT_FREE",
            },
        ]
