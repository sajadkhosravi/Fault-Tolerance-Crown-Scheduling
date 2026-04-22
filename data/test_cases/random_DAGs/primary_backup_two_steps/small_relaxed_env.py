from data.test_cases.random_DAGs.primary_backup_two_steps.small_strict_env import RDTestCase as StrictSmallRDTestCase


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
                "EDGE": {"count": 2, "type": "ADD"},
                "DEVICE": {"count": 4, "type": "ADD"},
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
                ("D0", "E1"),
                ("D1", "E1"),
                ("D2", "E1"),
                ("D3", "E1"),
            ],
        }
