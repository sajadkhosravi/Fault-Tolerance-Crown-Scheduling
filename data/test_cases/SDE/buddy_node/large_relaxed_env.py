from data.test_cases.SDE.primary_backup_two_steps.large_strict_env import SDETestCase as StrictLargeSDETestCase


class SDETestCase(StrictLargeSDETestCase):
    def __init__(self, deadline, method, method_type, backup, timestamp, preserve_mapping_level):
        super().__init__(
            deadline,
            method,
            method_type,
            backup,
            timestamp,
            preserve_mapping_level
        )
        self.env_type = "RELAXED"

    def get_sys_arch(self):
        return {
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
        }