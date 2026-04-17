
class TestCase:
    def __init__(self, id, data_path, env_type, size, deadline, method, method_type, backup, output_dir, time, preserve_mapping_level):
        self.id = id
        self.data_path = data_path
        self.env_type = env_type
        self.size = size
        self.deadline = deadline
        self.method = method
        self.method_type = method_type
        self.backup = backup
        self.output_dir = output_dir
        self.time = time
        self.preserve_mapping_level = preserve_mapping_level

    def get_sys_arch(self):
        return {}
    
    def get_optimizer_configs(self):
        return {
            "method_type": self.method_type,
            "method": self.method,
            "deadline": self.deadline,
            "output_dir": self.output_dir.format(
                SIZE=self.size,
                ENV_TYPE=self.env_type,
                METHOD_TYPE=self.method_type,
                DEADLINE=self.deadline,
                METHOD=self.method,
                TIME=self.time,
            ),
            "backup": self.backup,
            "preserve_mapping_level": self.preserve_mapping_level,
        }
    
    def get_steps(self):
        return []
    
    def get_run_config(self):
        return {
            "id": self.id,
            "sys_arch": self.get_sys_arch(),
            "optimizer_configs": self.get_optimizer_configs(),
            "steps": self.get_steps(),
        }