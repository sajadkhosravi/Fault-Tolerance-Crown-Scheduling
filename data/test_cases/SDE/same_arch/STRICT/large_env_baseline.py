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
                "id": "sde_large_env_baseline",
                "env": "STRICT",
                "sys_arch": {
                    "nodes": {
                        "CLOUD": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "EDGE": {
                            "count": 8,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 36,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"), ("E1", "C0"), ("E2", "C0"), ("E3", "C0"), ("E4", "C0"), ("E5", "C0"), ("E6", "C0"), ("E7", "C0"),

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"),("D3","E0"), ("D4", "E0"), ("D5", "E0"), ("D6","E0"), ("D7", "E0"), ("D8", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"),("D3","E1"), ("D4", "E1"), ("D5", "E1"), ("D6","E1"), ("D7", "E1"), ("D8", "E1"),
                        ("D0", "E2"), ("D1", "E2"), ("D2", "E2"),("D3","E2"), ("D4", "E2"), ("D5", "E2"), ("D6","E2"), ("D7", "E2"), ("D8", "E2"),
                        ("D0", "E3"), ("D1", "E3"), ("D2", "E3"),("D3","E3"), ("D4", "E3"), ("D5", "E3"), ("D6","E3"), ("D7", "E3"), ("D8", "E3"),
                        ("D0", "E4"), ("D1", "E4"), ("D2", "E4"),("D3","E4"), ("D4", "E4"), ("D5", "E4"), ("D6","E4"), ("D7", "E4"), ("D8", "E4"),
                        ("D0", "E5"), ("D1", "E5"), ("D2", "E5"),("D3","E5"), ("D4", "E5"), ("D5", "E5"), ("D6","E5"), ("D7", "E5"), ("D8", "E5"),
                        ("D0", "E6"), ("D1", "E6"), ("D2", "E6"),("D3","E6"), ("D4", "E6"), ("D5", "E6"), ("D6","E6"), ("D7", "E6"), ("D8", "E6"),
                        ("D0", "E7"), ("D1", "E7"), ("D2", "E7"),("D3","E7"), ("D4", "E7"), ("D5", "E7"), ("D6","E7"), ("D7", "E7"), ("D8", "E7"),
                        ("D9", "E0"), ("D10", "E0"), ("D11", "E0"),("D12","E0"), ("D13", "E0"), ("D14", "E0"), ("D15","E0"), ("D16", "E0"), ("D17", "E0"),
                        ("D9", "E1"), ("D10", "E1"), ("D11", "E1"),("D12","E1"), ("D13", "E1"), ("D14", "E1"), ("D15","E1"), ("D16", "E1"), ("D17", "E1"),
                        ("D9", "E2"), ("D10", "E2"), ("D11", "E2"),("D12","E2"), ("D13", "E2"), ("D14", "E2"), ("D15","E2"), ("D16", "E2"), ("D17", "E2"),
                        ("D9", "E3"), ("D10", "E3"), ("D11", "E3"),("D12","E3"), ("D13", "E3"), ("D14", "E3"), ("D15","E3"), ("D16", "E3"), ("D17", "E3"),
                        ("D9", "E4"), ("D10", "E4"), ("D11", "E4"),("D12","E4"), ("D13", "E4"), ("D14", "E4"), ("D15","E4"), ("D16", "E4"), ("D17", "E4"),
                        ("D9", "E5"), ("D10", "E5"), ("D11", "E5"),("D12","E5"), ("D13", "E5"), ("D14", "E5"), ("D15","E5"), ("D16", "E5"), ("D17", "E5"),
                        ("D9", "E6"), ("D10", "E6"), ("D11", "E6"),("D12","E6"), ("D13", "E6"), ("D14", "E6"), ("D15","E6"), ("D16", "E6"), ("D17", "E6"),
                        ("D9", "E7"), ("D10", "E7"), ("D11", "E7"),("D12","E7"), ("D13", "E7"), ("D14", "E7"), ("D15","E7"), ("D16", "E7"), ("D17", "E7"),

                    ]
                },
                "output_dir": self.output_dir,
                "method": self.method,
                "method_type": "DYNAMIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "sde_large_env_baseline",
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
                    {
                        "sys_arch": {
                            "nodes": {
                                "EDGE": [
                                    {
                                        "id": 4,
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
                                        "id": 5,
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
                                        "id": 6,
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
                                        "id": 7,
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
