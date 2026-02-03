"""
MMIP Simulator - Main Entry Point

Multimedia IP Simulator MVP using SimPy, NetworkX, and Dash Cytoscape
Following strict MVC Architecture Pattern
"""
import sys
from pathlib import Path
import simpy

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.model.hw_graph import HWGraph
from src.controller.arch_loader import ArchLoader
from src.controller.scenario_loader import ScenarioLoader
from src.controller.sim_runner import SimRunner
from src.view.dash_app import DashApp
from src.utils.logger import setup_logger


def main():
    """Main application entry point"""
    # Setup logging
    logger = setup_logger("mmip_sim")
    logger.info("Starting MMIP Simulator")
    
    # Configuration file paths
    config_dir = Path(__file__).parent / "config"
    arch_file = config_dir / "arch.yaml"
    scenario_file = config_dir / "scenario.json"
    
    # Verify configuration files exist
    if not arch_file.exists():
        logger.error(f"Architecture file not found: {arch_file}")
        return
    if not scenario_file.exists():
        logger.error(f"Scenario file not found: {scenario_file}")
        return
    
    # Create SimPy environment
    env = simpy.Environment()
    
    # Initialize Model (HWGraph)
    logger.info("Initializing hardware graph model...")
    hw_graph = HWGraph(env=env)
    
    # Load Architecture (Controller)
    logger.info(f"Loading architecture from {arch_file.name}...")
    ArchLoader.load_from_file(str(arch_file), hw_graph)
    logger.info(f"  - Subsystems: {len(hw_graph.get_subsystems())}")
    
    # Load Scenario (Controller)
    logger.info(f"Loading scenario from {scenario_file.name}...")
    ScenarioLoader.load_from_file(str(scenario_file), hw_graph)
    logger.info(f"  - Connections: {hw_graph.get_edge_count()}")
    
    # Print loaded structure
    logger.info("\nLoaded Hardware Structure:")
    for subsystem_id in hw_graph.get_subsystems():
        ips = hw_graph.get_ips_in_subsystem(subsystem_id)
        logger.info(f"  {subsystem_id}:")
        for ip_id in ips:
            logger.info(f"    - {ip_id}")
    
    logger.info("\nData Flow Connections:")
    for src, dst in hw_graph.get_connections():
        logger.info(f"  {src} -> {dst}")
    
    # Optional: Run SimPy simulation
    # Uncomment to enable simulation
    # logger.info("\nRunning simulation...")
    # sim_runner = SimRunner(hw_graph)
    # sim_runner.run_simulation(duration=10)
    
    # Start Visualization (View)
    logger.info("\nStarting Dash visualization...")
    dash_app = DashApp(hw_graph, title="MMIP Simulator - SoC Multimedia IP Visualization")
    dash_app.run(debug=True, host='127.0.0.1', port=8050)


if __name__ == "__main__":
    main()
