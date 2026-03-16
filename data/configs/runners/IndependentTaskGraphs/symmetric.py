deadline = "MODERATE"
output_dir = "./output/IndependentTaskGraphs/"

run_configs = [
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 6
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 12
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 3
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 6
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 6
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 12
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 3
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 6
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 6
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 12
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 3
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 6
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 6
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 12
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 3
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
                    "path": "./data/workflows/IndependentTaskGraphs/graph_ts{ID}_task_sets.graphml",
                    "instances": 6
                }
            ]
        ],
        "level": 4
    },
]
