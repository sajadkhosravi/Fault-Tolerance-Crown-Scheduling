from data.test_cases.random_DAGs.buddy_node.small_strict_env import RDTestCase as StrictSmallRDTestCase


class RDTestCase(StrictSmallRDTestCase):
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
                "DEVICE": {"count": 4, "type": "ADD"},
            },
            "links": [
                # EDGE -> CLOUD
                ("E0", "C0"),
                ("E1", "C0"),
                ("E2", "C0"),
                ("E3", "C0"),

                # EDGE -> EDGE
                #Internal communication between buddy nodes
                ("E0", "E1"),
                ("E1", "E0"),

                ("E2", "E3"),
                ("E3", "E2"),

                #External communication between nodes
                ("E0", "E2"),
                ("E2", "E0"),
                ("E0", "E3"),
                ("E3", "E0"),

                ("E1", "E2"),
                ("E2", "E1"),
                ("E1", "E3"),
                ("E3", "E1"),



                # DEVICE -> EDGE
                ("D0", "E0"),
                ("D1", "E0"),
                ("D2", "E0"),
                ("D3", "E0"),
                ("D0", "E1"),
                ("D1", "E1"),
                ("D2", "E1"),
                ("D3", "E1"),
                ("D0", "E2"),
                ("D1", "E2"),
                ("D2", "E2"),
                ("D3", "E2"),
                ("D0", "E3"),
                ("D1", "E3"),
                ("D2", "E3"),
                ("D3", "E3"),
            ],

            "buddy_nodes": [
                ("E0", "E1"),
                ("E2", "E3"),
            ],
        }
