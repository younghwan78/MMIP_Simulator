"""
Scenario Loader - JSON parser for data pipeline scenarios
"""
from typing import Dict, List, Any
import json
from pathlib import Path
from ..model.hw_graph import HWGraph


class ScenarioLoader:
    """Loads data pipeline scenarios from JSON configuration"""
    
    @staticmethod
    def load_from_file(filepath: str, hw_graph: HWGraph) -> None:
        """
        Load scenario from JSON file and add edges to HWGraph
        
        Args:
            filepath: Path to scenario.json file
            hw_graph: HWGraph instance to populate with edges
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        ScenarioLoader.load_from_dict(config, hw_graph)
    
    @staticmethod
    def load_from_dict(config: Dict[str, Any], hw_graph: HWGraph) -> None:
        """
        Load scenario from dictionary and add edges to HWGraph
        
        Args:
            config: Scenario configuration dictionary
            hw_graph: HWGraph instance to populate with edges
        """
        # Load subsystem-level pipeline connections (for Level 1 view)
        subsystem_pipeline = config.get('subsystem_pipeline', [])
        
        for connection in subsystem_pipeline:
            src = connection.get('src')
            dst = connection.get('dst')
            
            if src and dst:
                # Add edge representing subsystem-level data flow
                hw_graph.add_connection(src, dst, edge_type='subsystem')
        
        # Load IP-level pipeline connections
        pipeline = config.get('pipeline', [])
        
        for connection in pipeline:
            src = connection.get('src')
            dst = connection.get('dst')
            
            if src and dst:
                # Add edge representing data flow
                hw_graph.add_connection(src, dst)
        
        # Load module-level pipeline connections (IP-grouped)
        module_pipelines = config.get('module_pipelines', {})
        
        for ip_name, connections in module_pipelines.items():
            for connection in connections:
                src = connection.get('src')
                dst = connection.get('dst')
                
                if src and dst:
                    # Add edge representing module data flow within the IP
                    hw_graph.add_connection(src, dst, edge_type='module', parent_ip=ip_name)
