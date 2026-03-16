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
                "id": "SYMMETRIC_1",
                "env": "RELAXED",
                "output_dir": self.output_dir + "/STEP0/",
                "method": self.method,
                "method_type": "SYMMETRIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "SYMMETRIC_1",
                "level": 2,
                "sys_arch": {
                    "nodes": {
                        "CLOUD": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "EDGE": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 3,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"),

                        # EDGE -> EDGE

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"),
                    ]
                },
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 3,
                            }
                        ]
                    },
                ]
            },
            {
                "id": "SYMMETRIC_2",
                "env": "RELAXED",
                "output_dir": self.output_dir + "/STEP1/",
                "method": self.method,
                "method_type": "SYMMETRIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "SYMMETRIC_1",
                "level": 2,
                "sys_arch": {
                    "nodes": {
                        "CLOUD": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "EDGE": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 6,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"),

                        # EDGE -> EDGE

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"), ("D3", "E0"), ("D4", "E0"), ("D5", "E0"),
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
                ]
            },
            {
                "id": "SYMMETRIC_3",
                "env": "RELAXED",
                "output_dir": self.output_dir + "/STEP2/",
                "method": self.method,
                "method_type": "SYMMETRIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "SYMMETRIC_1",
                "level": 2,
                "sys_arch": {
                    "nodes": {
                        "CLOUD": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "EDGE": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 9,
                            "type": "ADD"
                        },
                    },
                    "links": [

                        # EDGE -> CLOUD
                        ("E0", "C0"),

                        # EDGE -> EDGE

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"), ("D3", "E0"), ("D4", "E0"), ("D5", "E0"),
                        ("D6", "E0"), ("D7", "E0"), ("D8", "E0"),
                    ]
                },
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "{SIZE}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                                "instances": 9,
                            }
                        ]
                    },
                ]
            },
            {
                "id": "SYMMETRIC_4",
                "env": "RELAXED",
                "output_dir": self.output_dir + "/STEP3/",
                "method": self.method,
                "method_type": "SYMMETRIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "base_run_config": "SYMMETRIC_1",
                "level": 2,
                "sys_arch": {
                    "nodes": {
                        "CLOUD": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "EDGE": {
                            "count": 1,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 12,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"),

                        # EDGE -> EDGE

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"), ("D3", "E0"), ("D4", "E0"), ("D5", "E0"),
                        ("D6", "E0"), ("D7", "E0"), ("D8", "E0"), ("D9", "E0"), ("D10", "E0"), ("D11", "E0"),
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
        ]


config = Config()
