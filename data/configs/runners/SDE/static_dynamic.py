deadline = "MODERATE"
output_dir = "./output/SDE/"


run_configs = [
    {
        "id": "STATIC/STEP1",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP2",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 6
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP3",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 8
                }
            ]
        ]
    },
    {
        "id": "DYNAMIC",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
        ]
    },
    {
        "id": "STATIC/STEP1",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP2",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 6
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP3",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 8
                }
            ]
        ]
    },
    {
        "id": "DYNAMIC",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
        ]
    },
    {
        "id": "STATIC/STEP1",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP2",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 6
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP3",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 8
                }
            ]
        ]
    },
    {
        "id": "DYNAMIC",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
        ]
    },
    {
        "id": "STATIC/STEP1",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP2",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 6
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP3",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 8
                }
            ]
        ]
    },
    {
        "id": "DYNAMIC",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ],
        ]
    },
    ###########
    {
        "id": "STATIC/STEP1",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 8
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP2",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 12
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP3",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 16
                }
            ]
        ]
    },
    {
        "id": "DYNAMIC",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
        ]
    },
    {
        "id": "STATIC/STEP1",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 8
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP2",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 12
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP3",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 16
                }
            ]
        ]
    },
    {
        "id": "DYNAMIC",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
        ]
    },
    {
        "id": "STATIC/STEP1",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 8
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP2",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 12
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP3",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 16
                }
            ]
        ]
    },
    {
        "id": "DYNAMIC",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
        ]
    },
    {
        "id": "STATIC/STEP1",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 8
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP2",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 12
                }
            ]
        ]
    },
    {
        "id": "STATIC/STEP3",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 16
                }
            ]
        ]
    },
    {
        "id": "DYNAMIC",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 4
                }
            ],
        ]
    },
]
