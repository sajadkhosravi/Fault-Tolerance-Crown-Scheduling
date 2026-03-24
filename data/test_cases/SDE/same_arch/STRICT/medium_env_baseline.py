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
                "id": "sde_medium_env_baseline",
                "env": "STRICT",
                "sys_arch": {
                    "nodes": {
                        "CLOUD": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "EDGE": {
                            "count": 4,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 18,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"), ("E1", "C0"), ("E2", "C0"), ("E3", "C0"),

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"),("D3","E0"), ("D4", "E0"), ("D5", "E0"), ("D6","E0"), ("D7", "E0"), ("D8", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"),("D3","E1"), ("D4", "E1"), ("D5", "E1"), ("D6","E1"), ("D7", "E1"), ("D8", "E1"),
                        ("D0", "E2"), ("D1", "E2"), ("D2", "E2"),("D3","E2"), ("D4", "E2"), ("D5", "E2"), ("D6","E2"), ("D7", "E2"), ("D8", "E2"),
                        ("D0", "E3"), ("D1", "E3"), ("D2", "E3"),("D3","E3"), ("D4", "E3"), ("D5", "E3"), ("D6","E3"), ("D7", "E3"), ("D8", "E3"),
                        ("D9", "E0"), ("D10", "E0"), ("D11", "E0"),("D12","E0"), ("D13", "E0"), ("D14", "E0"), ("D15","E0"), ("D16", "E0"), ("D17", "E0"),
                        ("D9", "E1"), ("D10", "E1"), ("D11", "E1"),("D12","E1"), ("D13", "E1"), ("D14", "E1"), ("D15","E1"), ("D16", "E1"), ("D17", "E1"),
                        ("D9", "E2"), ("D10", "E2"), ("D11", "E2"),("D12","E2"), ("D13", "E2"), ("D14", "E2"), ("D15","E2"), ("D16", "E2"), ("D17", "E2"),
                        ("D9", "E3"), ("D10", "E3"), ("D11", "E3"),("D12","E3"), ("D13", "E3"), ("D14", "E3"), ("D15","E3"), ("D16", "E3"), ("D17", "E3"),
                    ]
                },
                "output_dir": self.output_dir,
                "method": self.method,
                "method_type": "DYNAMIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "sde_medium_env_baseline",
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "hautalatg_1_SDE_2_cameras.graphml",
                                "instances": 4,
                            },
                            {
                                "path": self.data_path + "hautalatg_1_SDE_3_cameras.graphml",
                                "instances": 4,
                            },
                            {
                                "path": self.data_path + "hautalatg_1_SDE_4_cameras.graphml",
                                "instances": 4,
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
                    {
                        "sys_arch": {
                            "nodes": {
                                "EDGE": [
                                    {
                                        "id": 2,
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
                                        "id": 3,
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
