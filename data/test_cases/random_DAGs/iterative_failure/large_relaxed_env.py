from data.test_cases.random_DAGs.iterative_failure.large_strict_env import RDTestCase as StrictLargeRDTestCase


class RDTestCase(StrictLargeRDTestCase):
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
                "EDGE": {"count": 9, "type": "ADD"},
                "DEVICE": {"count": 18, "type": "ADD"},
            },
            "links": [
                # EDGE -> CLOUD
                ("E0", "C0"),
                ("E1", "C0"),

                # EDGE -> EDGE
                ("E0", "E1"),
                ("E0", "E3"),

                ("E1", "E0"),
                ("E1", "E2"),
                ("E1", "E4"),

                ("E2", "E1"),
                ("E2", "E5"),

                ("E3", "E0"),
                ("E3", "E4"),
                ("E3", "E6"),

                ("E4", "E1"),
                ("E4", "E3"),
                ("E4", "E5"),
                ("E4", "E7"),

                ("E5", "E2"),
                ("E5", "E4"),
                ("E5", "E8"),

                ("E6", "E3"),
                ("E6", "E7"),

                ("E7", "E4"),
                ("E7", "E6"),
                ("E7", "E8"),

                ("E8", "E5"),
                ("E8", "E7"),

                # DEVICE -> EDGE
                ("D0", "E0"),
                ("D1", "E0"),
                ("D2", "E0"),
                ("D3", "E0"),
                ("D6", "E0"),
                ("D7", "E0"),
                
                ("D0", "E1"),
                ("D1", "E1"),
                ("D2", "E1"),
                ("D3", "E1"),
                ("D4", "E1"),
                ("D5", "E1"),
                ("D8", "E1"),
                ("D9", "E1"),

                ("D2", "E2"),
                ("D3", "E2"),
                ("D4", "E2"),
                ("D5", "E2"),
                ("D10", "E2"),
                ("D11", "E2"),


                ("D0", "E3"),
                ("D1", "E3"),
                ("D6", "E3"),
                ("D7", "E3"),
                ("D8", "E3"),
                ("D9", "E3"),
                ("D12", "E3"),
                ("D13", "E3"),

                ("D2", "E4"),
                ("D3", "E4"),
                ("D6", "E4"),
                ("D7", "E4"),
                ("D8", "E4"),
                ("D9", "E4"),
                ("D10", "E4"),
                ("D11", "E4"),
                ("D14", "E4"),
                ("D15", "E4"),
                
                ("D4", "E5"),
                ("D5", "E5"),
                ("D8", "E5"),
                ("D9", "E5"),
                ("D10", "E5"),
                ("D11", "E5"),
                ("D16", "E5"),
                ("D17", "E5"),


                ("D6", "E6"),
                ("D7", "E6"),
                ("D12", "E6"),
                ("D13", "E6"),
                ("D14", "E6"),
                ("D15", "E6"),

                ("D8", "E7"),
                ("D9", "E7"),
                ("D12", "E7"),
                ("D13", "E7"),
                ("D14", "E7"),
                ("D15", "E7"),
                ("D16", "E7"),
                ("D17", "E7"),

                ("D10", "E8"),
                ("D11", "E8"),
                ("D14", "E8"),
                ("D15", "E8"),
                ("D16", "E8"),
                ("D17", "E8"),
            ],
        }