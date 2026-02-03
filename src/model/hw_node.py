"""
Hardware Node Classes with SimPy Integration
"""
from typing import Optional, Any, Dict
import simpy


class HWNode:
    """Base class for hardware nodes with SimPy process integration"""
    
    def __init__(
        self, 
        node_id: str, 
        node_type: str, 
        parent: Optional[str] = None,
        env: Optional[simpy.Environment] = None
    ):
        """
        Initialize a hardware node
        
        Args:
            node_id: Unique identifier for the node
            node_type: Type of node ('subsystem' or 'ip')
            parent: Parent node ID (for compound nodes)
            env: SimPy environment for simulation
        """
        self.node_id = node_id
        self.node_type = node_type
        self.parent = parent
        self.env = env
        self.attributes: Dict[str, Any] = {}
        
    def set_attribute(self, key: str, value: Any) -> None:
        """Set custom attribute for the node"""
        self.attributes[key] = value
        
    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get custom attribute from the node"""
        return self.attributes.get(key, default)
    
    def process_data(self, data: Any) -> Any:
        """
        Process data in this node (to be overridden by subclasses)
        
        Args:
            data: Input data to process
            
        Returns:
            Processed data
        """
        # Default implementation: pass-through
        if self.env:
            yield self.env.timeout(1)  # Simulate 1 time unit of processing
        return data
    
    def __repr__(self) -> str:
        return f"HWNode(id={self.node_id}, type={self.node_type}, parent={self.parent})"


class SubsystemNode(HWNode):
    """Subsystem node (parent/compound node)"""
    
    def __init__(self, node_id: str, env: Optional[simpy.Environment] = None):
        super().__init__(node_id, node_type='subsystem', parent=None, env=env)
        

class IPNode(HWNode):
    """IP Block node (child node)"""
    
    def __init__(
        self, 
        node_id: str, 
        parent: str,
        env: Optional[simpy.Environment] = None,
        processing_time: int = 1
    ):
        """
        Initialize an IP block node
        
        Args:
            node_id: Unique identifier for the IP
            parent: Parent subsystem ID
            env: SimPy environment
            processing_time: Time units for processing
        """
        super().__init__(node_id, node_type='ip', parent=parent, env=env)
        self.processing_time = processing_time
    
    def process_data(self, data: Any) -> Any:
        """
        Process data with configurable processing time
        
        Args:
            data: Input data
            
        Returns:
            Processed data after simulation delay
        """
        if self.env:
            yield self.env.timeout(self.processing_time)
        return data


class ModuleNode(HWNode):
    """Module node (child of IP block)"""
    
    def __init__(
        self,
        node_id: str,
        parent: str,
        env: Optional[simpy.Environment] = None,
        processing_time: int = 1
    ):
        """
        Initialize a module node
        
        Args:
            node_id: Unique identifier for the module
            parent: Parent IP block ID
            env: SimPy environment
            processing_time: Time units for processing
        """
        super().__init__(node_id, node_type='module', parent=parent, env=env)
        self.processing_time = processing_time
    
    def process_data(self, data: Any) -> Any:
        """
        Process data with configurable processing time
        
        Args:
            data: Input data
            
        Returns:
            Processed data after simulation delay
        """
        if self.env:
            yield self.env.timeout(self.processing_time)
        return data
