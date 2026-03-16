from src.component.architecture.node import Node
from src.component.architecture.strict_ecc import StrictECC


class RelaxedECC(StrictECC):
    def __init__(self, resources):
        super().__init__(resources)

        # ------------ Load communication links information ------------
        self.bandwidth_edge_to_edge = resources["communication_resources"]["bandwidth_edge_to_edge"]
        self.power_edge_to_edge = resources["communication_resources"]["power_edge_to_edge"]

        self.upload_bandwidth_edge_edge = resources["communication_resources"]["upload_bandwidth_edge_edge"]
        self.download_bandwidth_edge_edge = resources["communication_resources"]["download_bandwidth_edge_edge"]
        # =================================================

    def get_node_outgoing_links_volume(self, node, dest_type, deadline):
        # Link exists, determine type of nodes
        if self.nodes[node].layer == "DEVICE" and dest_type == "EDGE":
            # Volume depends on bandwidth and round length
            # Bandwidth is in MBit/s, deadline in s, volume in MB
            return (self.upload_bandwidth_device / 8) * deadline
        if self.nodes[node].layer == "EDGE" and dest_type == "CLOUD":
            return (self.upload_bandwidth_edge_cloud / 8) * deadline
        if self.nodes[node].layer == "EDGE" and dest_type == "EDGE":
            return (self.upload_bandwidth_edge_edge / 8) * deadline
        return 0.0

    def get_node_incoming_links_volume(self, node, src_type, deadline):
        if self.nodes[node].layer == "EDGE" and src_type == "DEVICE":
            # Volume depends on bandwidth and round length
            # Bandwidth is in MBit/s, deadline in s, volume in MB
            return (self.download_bandwidth_edge_device / 8) * deadline
        if self.nodes[node].layer == "CLOUD" and src_type == "EDGE":
            return (self.download_bandwidth_cloud / 8) * deadline
        if self.nodes[node].layer == "EDGE" and src_type == "EDGE":
            return (self.download_bandwidth_edge_edge / 8) * deadline
        return 0.0

    def get_comm_energy(self, orig_node, dest_node, data_amount):
        # data to transfer is given in MB
        # Bandwidth is in MBit/s, power in W
        if orig_node == dest_node:
            return 0.0
        elif self.nodes[orig_node].layer == "DEVICE" and self.nodes[dest_node].layer == "EDGE":
            bandwidth = self.bandwidth_device_to_edge
            power = self.power_device_to_edge
        elif self.nodes[orig_node].layer == "EDGE" and self.nodes[dest_node].layer == "CLOUD":
            bandwidth = self.bandwidth_edge_to_cloud
            power = self.power_edge_to_cloud
        elif self.nodes[orig_node].layer == "EDGE" and self.nodes[dest_node].layer == "EDGE":
            bandwidth = self.bandwidth_edge_to_edge
            power = self.power_edge_to_edge
        else:
            raise ValueError("Implausible node pair discovered in bandwidth request.")
        comm_duration = data_amount / (bandwidth / 8)
        # Communication energy is in J
        return comm_duration * power
