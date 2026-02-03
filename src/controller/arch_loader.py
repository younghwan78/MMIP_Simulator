"""
Architecture Loader - YAML parser for hardware architecture
"""
from typing import Dict, List, Any
import yaml
from pathlib import Path
from ..model.hw_graph import HWGraph


class ArchLoader:
    """Loads hardware architecture from YAML configuration"""
    
    @staticmethod
    def load_from_file(filepath: str, hw_graph: HWGraph) -> None:
        """
        Load architecture from YAML file and populate HWGraph
        
        Args:
            filepath: Path to arch.yaml file
            hw_graph: HWGraph instance to populate
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        ArchLoader.load_from_dict(config, hw_graph)
    
    @staticmethod
    def load_from_dict(config: Dict[str, Any], hw_graph: HWGraph) -> None:
        """
        Load architecture from dictionary and populate HWGraph
        
        Args:
            config: Architecture configuration dictionary
            hw_graph: HWGraph instance to populate
        """
        subsystems = config.get('subsystems', {})
        
        for subsystem_name, subsystem_data in subsystems.items():
            # Get subsystem position and size if available
            subsystem_pos = subsystem_data.get('position', {})
            subsystem_width = subsystem_data.get('width')
            subsystem_height = subsystem_data.get('height')
            
           # Create subsystem node
            subsystem_node = hw_graph.add_subsystem(subsystem_name)
            if subsystem_pos:
                subsystem_node.set_attribute('position', subsystem_pos)
            if subsystem_width:
                subsystem_node.set_attribute('width', subsystem_width)
            if subsystem_height:
                subsystem_node.set_attribute('height', subsystem_height)
            
            # Create IP nodes as children of the subsystem
            ips = subsystem_data.get('ips', {})
            for ip_name, ip_data in ips.items():
                # Get IP position and size if available
                ip_pos = ip_data.get('position', {})
                ip_width = ip_data.get('width')
                ip_height = ip_data.get('height')
                
                # Create IP node
                ip_node = hw_graph.add_ip(ip_name, parent_id=subsystem_name)
                if ip_pos:
                    ip_node.set_attribute('position', ip_pos)
                if ip_width:
                    ip_node.set_attribute('width', ip_width)
                if ip_height:
                    ip_node.set_attribute('height', ip_height)
                
                # Create module nodes if present
                modules = ip_data.get('modules', [])
                for module_item in modules:
                    if isinstance(module_item, dict):
                        module_name = module_item.get('name')
                        module_pos = module_item.get('position', {})
                    else:
                        module_name = module_item
                        module_pos = {}
                    
                    if module_name:
                        # Create module node
                        module_node = hw_graph.add_module(module_name, parent_id=ip_name)
                        if module_pos:
                            module_node.set_attribute('position', module_pos)
