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
            preserve_mapping_level,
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
                "EDGE": {"count": 18, "type": "ADD"},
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
                ("E9", "C0"),
                ("E10", "C0"),
                ("E11", "C0"),
                ("E12", "C0"),
                ("E13", "C0"),
                ("E14", "C0"),
                ("E15", "C0"),
                ("E16", "C0"),
                ("E17", "C0"),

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
                ("D6", "E1"),
                ("D7", "E1"),

                ("D0", "E2"),
                ("D1", "E2"),
                ("D2", "E2"),
                ("D3", "E2"),
                ("D4", "E2"),
                ("D5", "E2"),
                ("D8", "E2"),
                ("D9", "E2"),

                ("D0", "E3"),
                ("D1", "E3"),
                ("D2", "E3"),
                ("D3", "E3"),
                ("D4", "E3"),
                ("D5", "E3"),
                ("D8", "E3"),
                ("D9", "E3"),

                ("D2", "E4"),
                ("D3", "E4"),
                ("D4", "E4"),
                ("D5", "E4"),
                ("D10", "E4"),
                ("D11", "E4"),

                ("D2", "E5"),
                ("D3", "E5"),
                ("D4", "E5"),
                ("D5", "E5"),
                ("D10", "E5"),
                ("D11", "E5"),

                ("D0", "E6"),
                ("D1", "E6"),
                ("D6", "E6"),
                ("D7", "E6"),
                ("D8", "E6"),
                ("D9", "E6"),
                ("D12", "E6"),
                ("D13", "E6"),

                ("D0", "E7"),
                ("D1", "E7"),
                ("D6", "E7"),
                ("D7", "E7"),
                ("D8", "E7"),
                ("D9", "E7"),
                ("D12", "E7"),
                ("D13", "E7"),

                ("D2", "E8"),
                ("D3", "E8"),
                ("D6", "E8"),
                ("D7", "E8"),
                ("D8", "E8"),
                ("D9", "E8"),
                ("D10", "E8"),
                ("D11", "E8"),
                ("D14", "E8"),
                ("D15", "E8"),

                ("D2", "E9"),
                ("D3", "E9"),
                ("D6", "E9"),
                ("D7", "E9"),
                ("D8", "E9"),
                ("D9", "E9"),
                ("D10", "E9"),
                ("D11", "E9"),
                ("D14", "E9"),
                ("D15", "E9"),

                ("D4", "E10"),
                ("D5", "E10"),
                ("D8", "E10"),
                ("D9", "E10"),
                ("D10", "E10"),
                ("D11", "E10"),
                ("D16", "E10"),
                ("D17", "E10"),

                ("D4", "E11"),
                ("D5", "E11"),
                ("D8", "E11"),
                ("D9", "E11"),
                ("D10", "E11"),
                ("D11", "E11"),
                ("D16", "E11"),
                ("D17", "E11"),

                ("D6", "E12"),
                ("D7", "E12"),
                ("D12", "E12"),
                ("D13", "E12"),
                ("D14", "E12"),
                ("D15", "E12"),

                ("D6", "E13"),
                ("D7", "E13"),
                ("D12", "E13"),
                ("D13", "E13"),
                ("D14", "E13"),
                ("D15", "E13"),

                ("D8", "E14"),
                ("D9", "E14"),
                ("D12", "E14"),
                ("D13", "E14"),
                ("D14", "E14"),
                ("D15", "E14"),
                ("D16", "E14"),
                ("D17", "E14"),

                ("D8", "E15"),
                ("D9", "E15"),
                ("D12", "E15"),
                ("D13", "E15"),
                ("D14", "E15"),
                ("D15", "E15"),
                ("D16", "E15"),
                ("D17", "E15"),

                ("D10", "E16"),
                ("D11", "E16"),
                ("D14", "E16"),
                ("D15", "E16"),
                ("D16", "E16"),
                ("D17", "E16"),

                ("D10", "E17"),
                ("D11", "E17"),
                ("D14", "E17"),
                ("D15", "E17"),
                ("D16", "E17"),
                ("D17", "E17"),
            ],

            "buddy_nodes": [
                ("E0", "E1"),
                ("E2", "E3"),
                ("E4", "E5"),
                ("E6", "E7"),
                ("E8", "E9"),
                ("E10", "E11"),
                ("E12", "E13"),
                ("E14", "E15"),
                ("E16", "E17"),
            ],
        }

    def get_steps(self):
        return [
            {
                "name": "HALF_DEADLINE_OR_CORES",
                "task_graph": [
                    {
                        "path": self.data_path + "{GRAPH_SIZE}_graph_{G_ID}.graphml".format(G_ID=self.graph_instance_id, GRAPH_SIZE=self.graph_size),
                        "instances": 1 if self.graph_type == "random" else 18,
                    },
                ],
            },
            {
                "name": "BACKUP_MAPPING",
            },
        ]
