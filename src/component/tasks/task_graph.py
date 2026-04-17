from src.component.tasks.task import Task
from src.component.tasks.edge import Edge


class TaskGraph:

    def __init__(self, task_graph=None):
        self.backup = 0
        if task_graph is None:
            self.num_tasks = 0
            self.tasks = []
            self.sink_tasks = []
            self.source_tasks = []
            self.edges = {}
            self.last_instance_id = -1
        else:
            self.num_tasks = len(task_graph.vs)
            self.tasks = []
            self.sink_tasks = []
            self.source_tasks = []
            for idx in range(self.num_tasks):
                self.tasks.append(Task(idx, task_graph.vs[idx], task_graph.vs[idx]['instance']))
                if task_graph.vs[idx]['instance'] > self.last_instance_id:
                    self.last_instance_id = task_graph.vs[idx]['instance']
                if not task_graph.predecessors(task_graph.vs[idx]):
                    self.source_tasks.append(idx)
                if not task_graph.successors(task_graph.vs[idx]):
                    self.sink_tasks.append(idx)

            self.edges = {}
            for i in range(len(task_graph.es)):
                source = task_graph.es[i].source
                target = task_graph.es[i].target
                self.edges[(source, target)] = Edge(source, target, task_graph.es[i]['data_transfer'])

    def get_total_workload(self):
        total_workload = 0
        for i in range(len(self.tasks)):
            total_workload += self.tasks[i].workload

        return total_workload

    def get_total_data(self):
        total_data = 0
        for edge in self.edges:
            total_data += self.edges[edge].weight

        return total_data

    def add_tasks(self, new_task_graph):
        num_new_tasks = len(new_task_graph.vs)
        instance_id_offset = self.last_instance_id + 1
        for idx in range(num_new_tasks):
            self.tasks.append(Task(self.num_tasks + idx, new_task_graph.vs[idx],
                                   instance_id_offset + new_task_graph.vs[idx]['instance']))
            if instance_id_offset + new_task_graph.vs[idx]['instance'] > self.last_instance_id:
                self.last_instance_id = instance_id_offset + new_task_graph.vs[idx]['instance']
            if not new_task_graph.predecessors(new_task_graph.vs[idx]):
                self.source_tasks.append(self.num_tasks + idx)
            if not new_task_graph.successors(new_task_graph.vs[idx]):
                self.sink_tasks.append(self.num_tasks + idx)

        for i in range(len(new_task_graph.es)):
            source = self.num_tasks + new_task_graph.es[i].source
            target = self.num_tasks + new_task_graph.es[i].target
            self.edges[(source, target)] = Edge(source, target, new_task_graph.es[i]['data_transfer'])

        self.num_tasks += num_new_tasks

    def remove_tasks_by_instance_id(self, instance_id):
        task_to_be_removed = []
        for task in self.tasks:
            if task.instance == instance_id:
                task_to_be_removed.append(task)
                edge_to_be_removed = []
                for (src, dest) in self.edges:
                    if src == task.id or dest == task.id:
                        edge_to_be_removed.append((src, dest))
                for edge in edge_to_be_removed:
                    self.edges.pop(edge)
        for task in task_to_be_removed:
            self.tasks.remove(task)
            self.num_tasks -= 1

    def get_successor_tasks(self, t_id):
        connected_tasks = []

        for r, s in self.edges:
            if t_id == r:
                connected_tasks.append(s)

        return connected_tasks

    def get_predecessor_tasks(self, t_id):
        connected_tasks = []

        for r, s in self.edges:
            if t_id == s:
                connected_tasks.append(r)

        return connected_tasks
    
    def get_edges(self):
        edges_list = []
        for r, s in self.edges:
            e = self.edges[(r,s)]
            edges_list.append((e.src, e.dest, e.weight))

        return edges_list