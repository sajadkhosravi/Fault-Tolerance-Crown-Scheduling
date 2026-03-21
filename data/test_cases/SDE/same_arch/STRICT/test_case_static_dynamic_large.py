class Config:
    deadline = "MODERATE"
    deadline_type = "CONST"

    data_path = "./data/workflows/Custom/"
    output_dir = "./output/SDE/{TIME}/same_arch/{DEADLINE_TYPE}/{DEADLINE}/{ENV}_{METHOD}/{METHOD_TYPE}/"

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
                            "count": 3,
                            "type": "ADD"
                        },
                        "DEVICE": {
                            "count": 6,
                            "type": "ADD"
                        },
                    },
                    "links": [
                        # EDGE -> CLOUD
                        ("E0", "C0"), ("E1", "C0"), ("E2", "C0"),

                        # DEVICE -> EDGE
                        ("D0", "E0"), ("D1", "E0"), ("D2", "E0"),
                        ("D0", "E1"), ("D1", "E1"), ("D2", "E1"),
                        ("D3","E1"), ("D4", "E1"), ("D5", "E1"),
                        ("D3","E2"), ("D4", "E2"), ("D5", "E2"),
                    ]
                },
                "output_dir": self.output_dir,
                "method": self.method,
                "method_type": "DYNAMIC",
                "deadline": self.deadline,
                "deadline_type": self.deadline_type,
                "preserve_mapping_level": "CORE",
                "base_run_config": "DYNAMIC_2_4_6_8",
                "steps": [
                    {
                        "task_graph": [
                            {
                                "path": self.data_path + "custom_1.graphml",
                                "instances": 3,
                            },
                            {
                                "path": self.data_path + "custom_2.graphml",
                                "instances": 3,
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
                    # {
                    #     "sys_arch": {
                    #         "nodes": {
                    #             "EDGE": [
                    #                 {
                    #                     "id": 3,
                    #                     "type": "FAILED"
                    #                 }
                    #             ],
                    #         },
                    #     },
                    # },
                ]
            }
        ]


config = Config()
