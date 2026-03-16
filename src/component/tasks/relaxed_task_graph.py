from src.component.tasks.task import Task
from src.component.tasks.edge import Edge
from src.component.tasks.task_graph import TaskGraph


class RelaxedTaskGraph(TaskGraph):
    def __init__(self, task_graph=None):
        super().__init__(task_graph)
        if not task_graph is None:
            self.edges = {}
            for i in range(len(task_graph.es)):
                source = task_graph.es[i].source
                target = task_graph.es[i].target

                transition_task_info = {
                    'workload': 0,
                    'max_width': 1,
                    'task_type': 'TRANSFER',
                    'task_name': 'TRANSFER_' + str(i),
                    'instance': -1
                }
                transition_task = Task(self.num_tasks, transition_task_info, transition_task_info['instance'])

                self.tasks.append(transition_task)

                self.edges[(source, transition_task.id)] = Edge(source, transition_task.id, task_graph.es[i]['data_transfer'])
                self.edges[(transition_task.id, target)] = Edge(transition_task.id, target, task_graph.es[i]['data_transfer'])

                self.num_tasks += 1

    def add_tasks(self, new_task_graph):
        num_new_tasks = len(new_task_graph.vs)
        instance_id_offset = self.last_instance_id + 1
        task_id_offset = self.num_tasks
        for idx in range(num_new_tasks):
            self.tasks.append(Task(task_id_offset + idx, new_task_graph.vs[idx],
                                   instance_id_offset + new_task_graph.vs[idx]['instance']))
            if instance_id_offset + new_task_graph.vs[idx]['instance'] > self.last_instance_id:
                self.last_instance_id = instance_id_offset + new_task_graph.vs[idx]['instance']
            if not new_task_graph.predecessors(new_task_graph.vs[idx]):
                self.source_tasks.append(task_id_offset + idx)
            if not new_task_graph.successors(new_task_graph.vs[idx]):
                self.sink_tasks.append(task_id_offset + idx)

        self.num_tasks += num_new_tasks

        for i in range(len(new_task_graph.es)):
            source = task_id_offset + new_task_graph.es[i].source
            target = task_id_offset + new_task_graph.es[i].target

            transition_task_info = {
                'workload': 0,
                'max_width': 1,
                'task_type': 'TRANSFER',
                'task_name': 'TRANSFER_' + str(i),
                'instance': -1
            }
            transition_task = Task(self.num_tasks, transition_task_info, transition_task_info['instance'])

            self.tasks.append(transition_task)

            self.edges[(source, transition_task.id)] = Edge(source, transition_task.id,
                                                            new_task_graph.es[i]['data_transfer'])
            self.edges[(transition_task.id, target)] = Edge(transition_task.id, target,
                                                            new_task_graph.es[i]['data_transfer'])

            self.num_tasks += 1