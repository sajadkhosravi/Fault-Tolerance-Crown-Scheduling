class Config:
    deadline = "MODERATE"

    data_path = "./data/workflows/SDE/"
    output_dir = "./output/SDE/{DEADLINE}/{ENV_TYPE}_{METHOD}/{METHOD_TYPE}/{TIME}/"

    method = "ILP"
    method_type = "ITERATIVE_FAILURE"
    env_type = "RELAXED"

    @property
    def run_configs(self):
        return {
            "id": "sde_small_env_baseline",
            "sys_arch": {
                "env_type": self.env_type,
                "nodes": {
                    "CLOUD": {"count": 1, "type": "ADD"},
                    "EDGE": {"count": 2, "type": "ADD"},
                    "DEVICE": {"count": 8, "type": "ADD"},
                },
                "links": [
                    # EDGE -> CLOUD
                    ("E0", "C0"),
                    ("E1", "C0"),

                    # EDGE -> EDGE
                    ("E0", "E1"),
                    ("E1", "E0"),
                    
                    # DEVICE -> EDGE
                    ("D0", "E0"),
                    ("D1", "E0"),
                    ("D2", "E0"),
                    ("D3", "E0"),
                    ("D4", "E0"),
                    ("D5", "E0"),
                    ("D6", "E0"),
                    ("D7", "E0"),
                    ("D0", "E1"),
                    ("D1", "E1"),
                    ("D2", "E1"),
                    ("D3", "E1"),
                    ("D4", "E1"),
                    ("D5", "E1"),
                    ("D6", "E1"),
                    ("D7", "E1"),
                ],
            },
            "optimizer_configs": {
                "method_type": self.method_type,
                "method": self.method,
                "deadline": self.deadline,
                "output_dir": self.output_dir,
                "backup": 0,
                "preserve_mapping_level": "NODE",
            },
            "steps": [
                {
                    "name": "FAULT_FREE",
                    "task_graph": [
                        {
                            "path": self.data_path
                            + "hautalatg_1_SDE_4_cameras.graphml",
                            "instances": 2,
                        },
                    ]
                },
                {
                    "name": "NODE_1_FAILURE",
                    "sys_arch": {
                        "nodes": {
                            "EDGE": [{"id": 0, "type": "FAILED"}],
                        },
                    },
                },
                {
                    "name": "NODE_2_FAILURE",
                    "sys_arch": {
                        "nodes": {
                            "EDGE": [{"id": 1, "type": "FAILED"}],
                        },
                    },
                },
            ],
        }


config = Config()
