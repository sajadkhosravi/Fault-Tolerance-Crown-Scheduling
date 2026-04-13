from data.test_cases.SDE.primary_backup_two_steps.small_strict_env import SDETestCase as StrictSmallSDETestCase


class SDETestCase(StrictSmallSDETestCase):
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
                "EDGE": {"count": 4, "type": "ADD"},
                "DEVICE": {"count": 8, "type": "ADD"},
            },
            "links": [
                # EDGE -> CLOUD
                ("E0", "C0"),
                ("E1", "C0"),
                ("E2", "C0"),
                ("E3", "C0"),

                #EDGE -> EDGE
                ("E0", "E1"),
                ("E0", "E2"),
                ("E0", "E3"),

                ("E1", "E0"),
                ("E1", "E2"),
                ("E1", "E3"),
                
                ("E2", "E0"),
                ("E2", "E1"),
                ("E2", "E3"),
                
                ("E3", "E0"),
                ("E3", "E1"),
                ("E3", "E2"),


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
                ("D0", "E2"),
                ("D1", "E2"),
                ("D2", "E2"),
                ("D3", "E2"),
                ("D4", "E2"),
                ("D5", "E2"),
                ("D6", "E2"),
                ("D7", "E2"),
                ("D0", "E3"),
                ("D1", "E3"),
                ("D2", "E3"),
                ("D3", "E3"),
                ("D4", "E3"),
                ("D5", "E3"),
                ("D6", "E3"),
                ("D7", "E3"),
            ],
        }
