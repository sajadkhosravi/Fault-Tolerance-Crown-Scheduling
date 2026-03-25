class Config:
    deadline = "MODERATE"
    deadline_type = "CONST"

    data_path = "./data/workflows/SDE/"
    output_dir = "./output/SDE/{TIME}/same_arch/{DEADLINE_TYPE}/{DEADLINE}/{ENV}_{METHOD}/{METHOD_TYPE}/"

    method = "ILP"

    @property
    def run_configs(self):
        return [
            {
                "id": "sde_small_env_baseline",
                "env": "RELAXED",
                "sys_arch": {
                    "nodes": {
                        "CLOUD": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "EDGE": {
                            "count": 2,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 9,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"), ("E1", "C0"),

                        # EDGE -> EDGE
                        ("E0", "E1"),
                        ("E1", "E0"),

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"),("D3","E0"), ("D4", "E0"), ("D5", "E0"), ("D6","E0"), ("D7", "E0"), ("D8", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"),("D3","E1"), ("D4", "E1"), ("D5", "E1"), ("D6","E1"), ("D7", "E1"), ("D8", "E1"),
                    ]
                },
                "output_dir": self.output_dir,
                "method": self.method,
                "method_type": "DYNAMIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "sde_small_env_baseline",
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "hautalatg_1_SDE_2_cameras.graphml",
                                "instances": 1,
                            },
                            {
                                "path": self.data_path + "hautalatg_1_SDE_3_cameras.graphml",
                                "instances": 1,
                            },
                            {
                                "path": self.data_path + "hautalatg_1_SDE_4_cameras.graphml",
                                "instances": 1,
                            },
                        ]
                    },
                    {
                        "sys_arch": {
                            "nodes": {
                                "EDGE": [
                                    {
                                        "id": 0,
                                        "type": "FAILED"
                                    }
                                ],
                            },
                        },
                    },
                    {
                        "sys_arch": {
                            "nodes": {
                                "EDGE": [
                                    {
                                        "id": 1,
                                        "type": "FAILED"
                                    }
                                ],
                            },
                        },
                    },
                ]
            }
        ]


config = Config()
