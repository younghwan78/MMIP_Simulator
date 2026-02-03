"""
Hardware Graph using NetworkX
"""
from typing import List, Dict, Optional, Any, Tuple
import networkx as nx
from .hw_node import HWNode, SubsystemNode, IPNode
import simpy


class HWGraph:
    """Hardware Graph wrapper around NetworkX DiGraph"""
    
    def __init__(self, env: Optional[simpy.Environment] = None):
        """
        Initialize hardware graph
        
        Args:
            env: SimPy environment for simulation
        """
        self.graph = nx.DiGraph()
        self.env = env
        self.nodes_map: Dict[str, HWNode] = {}
        
    def add_subsystem(self, subsystem_id: str) -> SubsystemNode:
        """
        Add a subsystem (parent node) to the graph
        
        Args:
            subsystem_id: Unique identifier for the subsystem
            
        Returns:
            Created SubsystemNode
        """
        node = SubsystemNode(subsystem_id, env=self.env)
        self.graph.add_node(
            subsystem_id,
            node_type='subsystem',
            parent=None,
            node_obj=node
        )
        self.nodes_map[subsystem_id] = node
        return node
    
    def add_ip(
        self, 
        ip_id: str, 
        parent_id: str, 
        processing_time: int = 1
    ) -> IPNode:
        """
        Add an IP block (child node) to the graph
        
        Args:
            ip_id: Unique identifier for the IP
            parent_id: Parent subsystem ID
            processing_time: Processing time for simulation
            
        Returns:
            Created IPNode
        """
        node = IPNode(ip_id, parent=parent_id, env=self.env, processing_time=processing_time)
        self.graph.add_node(
            ip_id,
            node_type='ip',
            parent=parent_id,
            node_obj=node
        )
        self.nodes_map[ip_id] = node
        return node
    
    def add_module(
        self,
        module_id: str,
        parent_id: str,
        processing_time: int = 1
    ):
        """
        Add a module (child of IP block) to the graph
        
        Args:
            module_id: Unique identifier for the module
            parent_id: Parent IP block ID
            processing_time: Processing time for simulation
            
        Returns:
            Created ModuleNode
        """
        from .hw_node import ModuleNode
        node = ModuleNode(module_id, parent=parent_id, env=self.env, processing_time=processing_time)
        self.graph.add_node(
            module_id,
            node_type='module',
            parent=parent_id,
            node_obj=node
        )
        self.nodes_map[module_id] = node
        return node
    
    def add_connection(self, src_id: str, dst_id: str, **attributes) -> None:
        """
        Add a connection (edge) between two nodes
        
        Args:
            src_id: Source node ID
            dst_id: Destination node ID
            **attributes: Additional edge attributes
        """
        self.graph.add_edge(src_id, dst_id, **attributes)
    
    def get_node(self, node_id: str) -> Optional[HWNode]:
        """
        Get a node by its ID
        
        Args:
            node_id: Node identifier
            
        Returns:
            HWNode object or None if not found
        """
        return self.nodes_map.get(node_id)
    
    def get_subsystems(self) -> List[str]:
        """
        Get all subsystem node IDs
        
        Returns:
            List of subsystem IDs
        """
        return [
            node_id for node_id, data in self.graph.nodes(data=True)
            if data.get('node_type') == 'subsystem'
        ]
    
    def get_ips_in_subsystem(self, subsystem_id: str) -> List[str]:
        """
        Get all IP node IDs in a subsystem
        
        Args:
            subsystem_id: Subsystem identifier
            
        Returns:
            List of IP IDs in the subsystem
        """
        return [
            node_id for node_id, data in self.graph.nodes(data=True)
            if data.get('node_type') == 'ip' and data.get('parent') == subsystem_id
        ]
    
    def get_modules_in_ip(self, ip_id: str) -> List[str]:
        """
        Get all module node IDs in an IP block
        
        Args:
            ip_id: IP block identifier
            
        Returns:
            List of module IDs in the IP block
        """
        return [
            node_id for node_id, data in self.graph.nodes(data=True)
            if data.get('node_type') == 'module' and data.get('parent') == ip_id
        ]
    
    def get_connections(self) -> List[Tuple[str, str]]:
        """
        Get all connections (edges)
        
        Returns:
            List of (source, destination) tuples
        """
        return list(self.graph.edges())
    
    def to_cytoscape_elements(self) -> List[Dict[str, Any]]:
        """
        Convert graph to Cytoscape elements format
        
        Returns:
            List of Cytoscape elements (nodes and edges)
        """
        elements = []
        
        # Add nodes
        for node_id, data in self.graph.nodes(data=True):
            element = {
                'data': {
                    'id': node_id,
                    'label': node_id,
                    'node_type': data.get('node_type', 'unknown')
                }
            }
            
            # Add parent for compound nodes
            if data.get('parent'):
                element['data']['parent'] = data['parent']
            
            elements.append(element)
        
        # Add edges
        for src, dst, data in self.graph.edges(data=True):
            elements.append({
                'data': {
                    'source': src,
                    'target': dst,
                    'id': f"{src}-{dst}"
                }
            })
        
        return elements
    
    def get_node_count(self) -> int:
        """Get total number of nodes"""
        return self.graph.number_of_nodes()
    
    def get_edge_count(self) -> int:
        """Get total number of edges"""
        return self.graph.number_of_edges()
