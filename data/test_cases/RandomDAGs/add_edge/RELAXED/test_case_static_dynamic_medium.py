class Config:
    deadline = "MODERATE"
    deadline_type = "CONST"

    data_path = "./data/workflows/RandomDAGs/"
    output_dir = "./output/RandomDAGs/{TIME}/{SIZE}Graphs/add_edge/{DEADLINE_TYPE}/{DEADLINE}/{ENV}_{METHOD}/tg_{IDX}/{METHOD_TYPE}/"

    method = "ILP"

    @property
    def run_configs(self):
        return [
            {
                "id": "DYNAMIC_6_12_18_24",
                "env": "RELAXED",
                "output_dir": self.output_dir,
                "method": self.method,
                "method_type": "DYNAMIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "DYNAMIC_6_12_18_24",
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
                            "count": 6,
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
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"), ("D3", "E0"), ("D4", "E0"), ("D5", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"), ("D3", "E1"), ("D4", "E1"), ("D5", "E1"),
                    ]
                },
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 6,
                            }
                        ]
                    },
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 6,
                            }
                        ],
                        "sys_arch": {
                            "nodes": {
                                "DEVICE": {
                                    "count": 6,
                                    "type": "ADD"
                                },
                                "EDGE": {
                                    "count": 2,
                                    "type": "ADD"
                                },
                            },
                            "links": [
                                # EDGE -> CLOUD
                                ("E2", "C0"), ("E3", "C0"),

                                # EDGE -> EDGE
                                ("E1", "E2"), ("E2", "E3"),
                                ("E2", "E1"), ("E3", "E2"),

                                # DEVICE -> EDGE
                                ("D6", "E2"), ("D7", "E2"), ("D8", "E2"), ("D9", "E2"), ("D10", "E2"), ("D11", "E2"),
                                ("D6", "E3"), ("D7", "E3"), ("D8", "E3"), ("D9", "E3"), ("D10", "E3"), ("D11", "E3"),
                            ]
                        },
                    },
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 6,
                            }
                        ],
                        "sys_arch": {
                            "nodes": {
                                "DEVICE": {
                                    "count": 6,
                                    "type": "ADD"
                                },
                                "EDGE": {
                                    "count": 2,
                                    "type": "ADD"
                                }
                            },
                            "links": [
                                # EDGE -> CLOUD
                                ("E4", "C0"), ("E5", "C0"),

                                # EDGE -> EDGE
                                ("E3", "E4"), ("E4", "E5"),
                                ("E4", "E3"), ("E5", "E4"),

                                # DEVICE -> EDGE
                                ("D12", "E4"), ("D13", "E4"), ("D14", "E4"), ("D15", "E4"), ("D16", "E4"),
                                ("D17", "E4"),
                                ("D12", "E5"), ("D13", "E5"), ("D14", "E5"), ("D15", "E5"), ("D16", "E5"),
                                ("D17", "E5"),
                            ]
                        },
                    },
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 6,
                            }
                        ],
                        "sys_arch": {
                            "nodes": {
                                "DEVICE": {
                                    "count": 6,
                                    "type": "ADD"
                                },
                                "EDGE": {
                                    "count": 2,
                                    "type": "ADD"
                                }
                            },
                            "links": [
                                # EDGE -> CLOUD
                                ("E6", "C0"), ("E7", "C0"),

                                # EDGE -> EDGE
                                ("E5", "E6"), ("E6", "E7"),
                                ("E6", "E5"), ("E7", "E6"),

                                # DEVICE -> EDGE
                                ("D18", "E6"), ("D19", "E6"), ("D20", "E6"), ("D21", "E6"), ("D22", "E6"),
                                ("D23", "E6"),
                                ("D18", "E7"), ("D19", "E7"), ("D20", "E7"), ("D21", "E7"), ("D22", "E7"),
                                ("D23", "E7"),
                            ]
                        },
                    },
                ]
            },
            {
                "id": "STATIC_4",
                "env": "RELAXED",
                "output_dir": self.output_dir + "/STEP1/",
                "method": self.method,
                "method_type": "STATIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "DYNAMIC_6_12_18_24",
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
                            "count": 12,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"), ("E1", "C0"), ("E2", "C0"), ("E3", "C0"),

                        # EDGE -> EDGE
                        ("E0", "E1"), ("E1", "E2"), ("E2", "E3"),
                        ("E1", "E0"), ("E2", "E1"), ("E3", "E2"),

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"), ("D3", "E0"), ("D4", "E0"), ("D5", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"), ("D3", "E1"), ("D4", "E1"), ("D5", "E1"),
                        ("D6", "E2"), ("D7", "E2"), ("D8", "E2"), ("D9", "E2"), ("D10", "E2"), ("D11", "E2"),
                        ("D6", "E3"), ("D7", "E3"), ("D8", "E3"), ("D9", "E3"), ("D10", "E3"), ("D11", "E3"),
                    ]
                },
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 12,
                            }
                        ]
                    },
                ]
            },
            {
                "id": "STATIC_6",
                "env": "RELAXED",
                "output_dir": self.output_dir + "/STEP2/",
                "method": self.method,
                "method_type": "STATIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "DYNAMIC_6_12_18_24",
                "sys_arch": {
                    "nodes": {
                        "CLOUD": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "EDGE": {
                            "count": 6,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 18,
                            "type": "ADD"
                        },
                    },
                    "links": [

                        # EDGE -> CLOUD
                        ("E0", "C0"), ("E1", "C0"), ("E2", "C0"), ("E3", "C0"), ("E4", "C0"), ("E5", "C0"),

                        # EDGE -> EDGE
                        ("E0", "E1"), ("E1", "E2"), ("E2", "E3"), ("E3", "E4"), ("E4", "E5"),
                        ("E1", "E0"), ("E2", "E1"), ("E3", "E2"), ("E4", "E3"), ("E5", "E4"),

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"), ("D3", "E0"), ("D4", "E0"), ("D5", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"), ("D3", "E1"), ("D4", "E1"), ("D5", "E1"),
                        ("D6", "E2"), ("D7", "E2"), ("D8", "E2"), ("D9", "E2"), ("D10", "E2"), ("D11", "E2"),
                        ("D6", "E3"), ("D7", "E3"), ("D8", "E3"), ("D9", "E3"), ("D10", "E3"), ("D11", "E3"),
                        ("D12", "E4"), ("D13", "E4"), ("D14", "E4"), ("D15", "E4"), ("D16", "E4"), ("D17", "E4"),
                        ("D12", "E5"), ("D13", "E5"), ("D14", "E5"), ("D15", "E5"), ("D16", "E5"), ("D17", "E5"),
                    ]
                },
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 18,
                            }
                        ]
                    },
                ]
            },
            {
                "id": "STATIC_8",
                "env": "RELAXED",
                "output_dir": self.output_dir + "/STEP3/",
                "method": self.method,
                "method_type": "STATIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "DYNAMIC_6_12_18_24",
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
                            "count": 24,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"), ("E1", "C0"), ("E2", "C0"), ("E3", "C0"), ("E4", "C0"), ("E5", "C0"),
                        ("E6", "C0"), ("E7", "C0"),

                        # EDGE -> EDGE
                        ("E0", "E1"), ("E1", "E2"), ("E2", "E3"), ("E3", "E4"), ("E4", "E5"), ("E5", "E6"),
                        ("E6", "E7"),
                        ("E1", "E0"), ("E2", "E1"), ("E3", "E2"), ("E4", "E3"), ("E5", "E4"), ("E6", "E5"),
                        ("E7", "E6"),

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"), ("D3", "E0"), ("D4", "E0"), ("D5", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"), ("D3", "E1"), ("D4", "E1"), ("D5", "E1"),
                        ("D6", "E2"), ("D7", "E2"), ("D8", "E2"), ("D9", "E2"), ("D10", "E2"), ("D11", "E2"),
                        ("D6", "E3"), ("D7", "E3"), ("D8", "E3"), ("D9", "E3"), ("D10", "E3"), ("D11", "E3"),
                        ("D12", "E4"), ("D13", "E4"), ("D14", "E4"), ("D15", "E4"), ("D16", "E4"), ("D17", "E4"),
                        ("D12", "E5"), ("D13", "E5"), ("D14", "E5"), ("D15", "E5"), ("D16", "E5"), ("D17", "E5"),
                        ("D18", "E6"), ("D19", "E6"), ("D20", "E6"), ("D21", "E6"), ("D22", "E6"), ("D23", "E6"),
                        ("D18", "E7"), ("D19", "E7"), ("D20", "E7"), ("D21", "E7"), ("D22", "E7"), ("D23", "E7"),
                    ]
                },
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 24,
                            }
                        ]
                    },
                ]
            },
        ]


config = Config()
