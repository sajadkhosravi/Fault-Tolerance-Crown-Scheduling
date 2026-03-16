class Config:
    deadline = "MODERATE"
    deadline_type = "CONST"

    data_path = "./data/workflows/RandomDAGs/"
    output_dir = "./output/RandomDAGs/{TIME}/{SIZE}Graphs/same_arch/{DEADLINE_TYPE}/{DEADLINE}/{ENV}_{METHOD}/tg_{IDX}/{METHOD_TYPE}/"

    method = "ILP"

    @property
    def run_configs(self):
        return [
            {
                "id": "DYNAMIC_2_4_6_8",
                "env": "RELAXED",
                "output_dir": self.output_dir,
                "method": self.method,
                "method_type": "DYNAMIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "DYNAMIC_2_4_6_8",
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
                            },
                            "links": [
                                # EDGE -> CLOUD

                                # EDGE -> EDGE

                                # DEVICE -> EDGE
                                ("D6", "E0"), ("D7", "E0"), ("D8", "E0"), ("D9", "E0"), ("D10", "E0"), ("D11", "E0"),
                                ("D6", "E1"), ("D7", "E1"), ("D8", "E1"), ("D9", "E1"), ("D10", "E1"), ("D11", "E1"),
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
                            },
                            "links": [
                                # EDGE -> CLOUD

                                # EDGE -> EDGE

                                # DEVICE -> EDGE
                                ("D12", "E0"), ("D13", "E0"), ("D14", "E0"), ("D15", "E0"), ("D16", "E0"),
                                ("D17", "E0"),
                                ("D12", "E1"), ("D13", "E1"), ("D14", "E1"), ("D15", "E1"), ("D16", "E1"),
                                ("D17", "E1"),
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
                            },
                            "links": [
                                # EDGE -> CLOUD

                                # EDGE -> EDGE

                                # DEVICE -> EDGE
                                ("D18", "E0"), ("D19", "E0"), ("D20", "E0"), ("D21", "E0"), ("D22", "E0"),
                                ("D23", "E0"),
                                ("D18", "E1"), ("D19", "E1"), ("D20", "E1"), ("D21", "E1"), ("D22", "E1"),
                                ("D23", "E1"),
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
                "base_run_config": "DYNAMIC_2_4_6_8",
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
                            "count": 12,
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
                        ("D6", "E0"), ("D7", "E0"), ("D8", "E0"), ("D9", "E0"), ("D10", "E0"), ("D11", "E0"),
                        ("D6", "E1"), ("D7", "E1"), ("D8", "E1"), ("D9", "E1"), ("D10", "E1"), ("D11", "E1"),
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
                "base_run_config": "DYNAMIC_2_4_6_8",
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
                            "count": 18,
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
                        ("D6", "E0"), ("D7", "E0"), ("D8", "E0"), ("D9", "E0"), ("D10", "E0"), ("D11", "E0"),
                        ("D6", "E1"), ("D7", "E1"), ("D8", "E1"), ("D9", "E1"), ("D10", "E1"), ("D11", "E1"),
                        ("D12", "E0"), ("D13", "E0"), ("D14", "E0"), ("D15", "E0"), ("D16", "E0"), ("D17", "E0"),
                        ("D12", "E1"), ("D13", "E1"), ("D14", "E1"), ("D15", "E1"), ("D16", "E1"), ("D17", "E1"),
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
                "base_run_config": "DYNAMIC_2_4_6_8",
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
                            "count": 24,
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
                        ("D6", "E0"), ("D7", "E0"), ("D8", "E0"), ("D9", "E0"), ("D10", "E0"), ("D11", "E0"),
                        ("D6", "E1"), ("D7", "E1"), ("D8", "E1"), ("D9", "E1"), ("D10", "E1"), ("D11", "E1"),
                        ("D12", "E0"), ("D13", "E0"), ("D14", "E0"), ("D15", "E0"), ("D16", "E0"), ("D17", "E0"),
                        ("D12", "E1"), ("D13", "E1"), ("D14", "E1"), ("D15", "E1"), ("D16", "E1"), ("D17", "E1"),
                        ("D18", "E0"), ("D19", "E0"), ("D20", "E0"), ("D21", "E0"), ("D22", "E0"), ("D23", "E0"),
                        ("D18", "E1"), ("D19", "E1"), ("D20", "E1"), ("D21", "E1"), ("D22", "E1"), ("D23", "E1"),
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
