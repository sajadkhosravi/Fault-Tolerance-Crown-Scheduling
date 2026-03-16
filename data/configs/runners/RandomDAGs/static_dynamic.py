deadline = "MODERATE"
output_dir = "./output/RandomDAGs/"

run_configs = [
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
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 24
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
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 12
                }
            ],
            [
                {
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 12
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
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 24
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
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 12
                }
            ],
            [
                {
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 12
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
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 24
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
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 12
                }
            ],
            [
                {
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 12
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
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 24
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
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 12
                }
            ],
            [
                {
                    "path": "./data/workflows/RandomDAGs/{SIZE_PATH}Graphs/graph_ts{ID}_{SIZE}_task_sets.graphml",
                    "instances": 12
                }
            ],
        ]
    },
]
