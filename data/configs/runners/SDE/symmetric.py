deadline = "MODERATE"
output_dir = "./output/SDE/"

run_configs = [
    {
        "id": "SYMMETRIC2/STEP0",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 1
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP1",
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
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP2",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 3
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP3",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP0",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 1
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP1",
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
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP2",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 3
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP3",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP0",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 1
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP1",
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
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP2",
        "env": "STRICT",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 3
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP3",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP0",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 1
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP1",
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
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP2",
        "env": "RELAXED",
        "env_size": "MEDIUM",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 3
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP3",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP0",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP1",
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
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP2",
        "env": "STRICT",
        "env_size": "LARGE",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP3",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC4/STEP0",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 1
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP1",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP2",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 3
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP3",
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
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC2/STEP0",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP1",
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
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP2",
        "env": "RELAXED",
        "env_size": "LARGE",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP3",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC4/STEP0",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 1
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP1",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP2",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "ILP",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 3
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP3",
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
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC2/STEP0",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP1",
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
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP2",
        "env": "STRICT",
        "env_size": "LARGE",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP3",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC4/STEP0",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 1
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP1",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP2",
        "env": "STRICT",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 3
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP3",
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
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC2/STEP0",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP1",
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
            ]
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP2",
        "env": "RELAXED",
        "env_size": "LARGE",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC2/STEP3",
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
        ],
        "level": 2
    },
    {
        "id": "SYMMETRIC4/STEP0",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 1
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP1",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 2
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP2",
        "env": "RELAXED",
        "env_size": "LARGE",
        "output_dir": output_dir,
        "method": "SAST",
        "deadline": deadline,
        "task_graphs": [
            [
                {
                    "path": "./data/workflows/SDE/hautalatg_1_SDE.graphml",
                    "instances": 3
                }
            ]
        ],
        "level": 4
    },
    {
        "id": "SYMMETRIC4/STEP3",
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
            ]
        ],
        "level": 4
    },
]
