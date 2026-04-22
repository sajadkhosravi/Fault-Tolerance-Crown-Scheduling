from data.test_cases.random_DAGs.buddy_node.medium_strict_env import RDTestCase as StrictMediumRDTestCase


class RDTestCase(StrictMediumRDTestCase):
    def __init__(self, deadline, method, method_type, backup, timestamp, preserve_mapping_level, tg_size, tg_instance_id):
        super().__init__(
            deadline,
            method,
            method_type,
            backup,
            timestamp,
            preserve_mapping_level,
            tg_size,
            tg_instance_id
        )
        self.env_type = "RELAXED"

    def get_sys_arch(self):
        return {
            "env_type": self.env_type,
            "nodes": {
                "CLOUD": {"count": 1, "type": "ADD"},
                "EDGE": {"count": 4, "type": "ADD"},
                "DEVICE": {"count": 8, "type": "ADD"},
            },
            "links": [
                # EDGE -> CLOUD
                ("E0", "C0"),
                ("E1", "C0"),
                ("E2", "C0"),
                ("E3", "C0"),
                ("E4", "C0"),
                ("E5", "C0"),
                ("E6", "C0"),
                ("E7", "C0"),

                # EDGE -> EDGE

                #Internal communication between buddy nodes
                ("E0", "E1"),
                ("E1", "E0"),

                ("E2", "E3"),
                ("E3", "E2"),

                ("E4", "E5"),
                ("E5", "E4"),

                ("E6", "E7"),
                ("E7", "E6"),

                #External communication between nodes
                ("E0", "E2"),
                ("E0", "E3"),
                ("E0", "E4"),
                ("E0", "E5"),

                ("E1", "E2"),
                ("E1", "E3"),
                ("E1", "E4"),
                ("E1", "E5"),

                ("E2", "E0"),
                ("E2", "E1"),
                ("E2", "E6"),
                ("E2", "E7"),

                ("E3", "E0"),
                ("E3", "E2"),
                ("E3", "E6"),
                ("E3", "E7"),

                ("E4", "E0"),
                ("E4", "E1"),
                ("E4", "E6"),
                ("E4", "E7"),

                ("E5", "E0"),
                ("E5", "E1"),
                ("E5", "E6"),
                ("E5", "E7"),

                ("E6", "E2"),
                ("E6", "E3"),
                ("E6", "E4"),
                ("E6", "E5"),

                ("E7", "E2"),
                ("E7", "E3"),
                ("E7", "E4"),
                ("E7", "E5"),

                # DEVICE -> EDGE
                ("D0", "E0"),
                ("D1", "E0"),
                ("D2", "E0"),
                ("D3", "E0"),
                ("D4", "E0"),
                ("D5", "E0"),

                ("D0", "E1"),
                ("D1", "E1"),
                ("D2", "E1"),
                ("D3", "E1"),
                ("D4", "E1"),
                ("D5", "E1"),

                ("D0", "E2"),
                ("D1", "E2"),
                ("D2", "E2"),
                ("D3", "E2"),
                ("D6", "E2"),
                ("D7", "E2"),

                ("D0", "E3"),
                ("D1", "E3"),
                ("D2", "E3"),
                ("D3", "E3"),
                ("D6", "E3"),
                ("D7", "E3"),

                ("D0", "E4"),
                ("D1", "E4"),
                ("D4", "E4"),
                ("D5", "E4"),
                ("D6", "E4"),
                ("D7", "E4"),

                ("D0", "E5"),
                ("D1", "E5"),
                ("D4", "E5"),
                ("D5", "E5"),
                ("D6", "E5"),
                ("D7", "E5"),

                ("D2", "E6"),
                ("D3", "E6"),
                ("D4", "E6"),
                ("D5", "E6"),
                ("D6", "E6"),
                ("D7", "E6"),

                ("D2", "E7"),
                ("D3", "E7"),
                ("D4", "E7"),
                ("D5", "E7"),
                ("D6", "E7"),
                ("D7", "E7"),
            ],

            "buddy_nodes": [
                ("E0", "E1"),
                ("E2", "E3"),
                ("E4", "E5"),
                ("E6", "E7"),
            ],
        }
