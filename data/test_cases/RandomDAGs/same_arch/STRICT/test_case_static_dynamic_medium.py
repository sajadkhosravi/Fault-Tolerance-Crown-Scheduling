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
                            "count": 6,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"), ("E1", "C0"), ("E2", "C0"), ("E3", "C0"),

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"), ("D3",
                                                                   "E0"), ("D4", "E0"), ("D5", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"), ("D3",
                                                                   "E1"), ("D4", "E1"), ("D5", "E1"),
                        ("D0", "E2"), ("D1", "E2"), ("D2", "E2"), ("D3",
                                                                   "E2"), ("D4", "E2"), ("D5", "E2"),
                        ("D0", "E3"), ("D1", "E3"), ("D2", "E3"), ("D3",
                                                                   "E3"), ("D4", "E3"), ("D5", "E3"),
                    ]
                },
                "output_dir": self.output_dir,
                "method": self.method,
                "method_type": "DYNAMIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "DYNAMIC_2_4_6_8",
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 24,
                            }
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
            },
        ]


config = Config()
