"""
Simulation Runner - SimPy simulation orchestration
"""
from typing import Optional
import simpy
from ..model.hw_graph import HWGraph


class SimRunner:
    """SimPy simulation orchestrator"""
    
    def __init__(self, hw_graph: HWGraph):
        """
        Initialize simulation runner
        
        Args:
            hw_graph: Hardware graph to simulate
        """
        self.hw_graph = hw_graph
        self.env = hw_graph.env
    
    def run_simulation(self, duration: int = 100) -> None:
        """
        Run the simulation
        
        Args:
            duration: Simulation duration in time units
        """
        if not self.env:
            print("Warning: No SimPy environment configured")
            return
        
        # Start simulation
        self.env.run(until=duration)
        print(f"Simulation completed at time {self.env.now}")
    
    def create_data_flow_process(self, pipeline_path: list):
        """
        Create a SimPy process for data flow through pipeline
        
        Args:
            pipeline_path: List of node IDs representing the pipeline
            
        Returns:
            SimPy process
        """
        def process_flow(env):
            data = {"timestamp": env.now, "value": "initial_data"}
            current_path = []
            
            for node_id in pipeline_path:
                node = self.hw_graph.get_node(node_id)
                if node:
                    print(f"[{env.now}] Processing at {node_id}")
                    # Process data at this node
                    yield from node.process_data(data)
                    current_path.append(node_id)
                    data["path"] = current_path
            
            print(f"[{env.now}] Data flow completed: {' -> '.join(current_path)}")
        
        if self.env:
            return self.env.process(process_flow(self.env))
        return None
