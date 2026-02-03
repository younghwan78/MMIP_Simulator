# MMIP Simulator - Design Document

## Table of Contents
- [Architecture Overview](#architecture-overview)
- [MVC Pattern Implementation](#mvc-pattern-implementation)
- [Component Details](#component-details)
- [Data Flow](#data-flow)
- [Configuration System](#configuration-system)
- [Extensibility](#extensibility)
- [Visualization Layer](#visualization-layer)

---

## Architecture Overview

MMIP Simulator is a **SoC Multimedia IP Visualization and Simulation Tool** built using the **Model-View-Controller (MVC)** architectural pattern. The system allows users to define hardware architectures via YAML configuration files and visualize them interactively through a web interface.

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    main.py (Entry Point)                 │
└─────────────────────────────────────────────────────────┘
                            │
           ┌────────────────┼────────────────┐
           │                │                │
           ▼                ▼                ▼
    ┌──────────┐     ┌──────────┐    ┌──────────┐
    │  Model   │◄────┤Controller│───►│   View   │
    └──────────┘     └──────────┘    └──────────┘
         │                │                │
         │                │                │
    HW Graph       Loaders/Logic      Dash Web UI
```

### Directory Structure

```
mmip_sim/
├── main.py                 # Application entry point
├── config/                 # Configuration files
│   ├── arch.yaml          # Hardware architecture definition
│   ├── scenario.json      # Data flow connections
│   ├── COORDINATE_GUIDE.md
│   └── MODULE_PIPELINE_GUIDE.md
├── src/
│   ├── model/             # Model Layer (Data & Business Logic)
│   │   ├── hw_node.py     # Node entities (Subsystem, IP, Module)
│   │   └── hw_graph.py    # Graph data structure
│   ├── controller/        # Controller Layer (Data Loading & Processing)
│   │   ├── arch_loader.py     # Architecture loader
│   │   └── scenario_loader.py # Scenario loader
│   └── view/              # View Layer (User Interface)
│       └── dash_app.py    # Dash web visualization
└── docs/                  # Documentation
```

---

## MVC Pattern Implementation

### Model Layer (`src/model/`)

**Responsibility**: Defines the **data structures** and **business logic** for hardware representation.

#### Key Components:

1. **`HWNode` (Abstract Base Class)**
   - Represents a generic hardware node
   - Attributes: `node_id`, `node_type`, `parent`, `attributes`
   - Methods: `set_attribute()`, `get_attribute()`, `to_dict()`

2. **`SubsystemNode`**: Top-level hardware blocks (e.g., ISP_TOP, DISP_TOP)
3. **`IPNode`**: IP blocks within subsystems (e.g., CSIS, BYRP, DPU)
4. **`ModuleNode`**: Modules within IPs (e.g., DC-PHY, BayerDNS)

5. **`HWGraph`**
   - Manages the complete hardware hierarchy using NetworkX
   - Stores nodes in `nodes_map: Dict[str, HWNode]`
   - Tracks connections (edges) between nodes
   - Provides query methods: `get_subsystems()`, `get_ips_in_subsystem()`, etc.

**Design Principle**: The Model is **framework-agnostic**. It can work with any View or Controller implementation.

---

### Controller Layer (`src/controller/`)

**Responsibility**: **Loads configuration data** and **populates the Model**.

#### Key Components:

1. **`ArchLoader`**
   - Loads `arch.yaml` configuration
   - Parses subsystems, IPs, modules, and their attributes (position, width, height)
   - Populates `HWGraph` with nodes

2. **`ScenarioLoader`**
   - Loads `scenario.json` configuration
   - Defines data flow connections between nodes
   - Adds edges to `HWGraph`

**Design Principle**: Controllers are **stateless** and act as **data transformers** from configuration files to Model objects.

---

### View Layer (`src/view/`)

**Responsibility**: **Presents data** to users and **handles user interactions**.

#### Key Components:

1. **`DashApp`**
   - Web-based visualization using Dash + Cytoscape.js
   - Displays hardware graph with hierarchical navigation (Level 1/2/3)
   - Handles user interactions (level buttons, refresh)
   - Uses **session storage** to persist UI state across page refreshes

**Features**:
- **3-Level Visualization**:
  - Level 1: Subsystems only
  - Level 2: Subsystems + IPs
  - Level 3: Full hierarchy (Subsystems + IPs + Modules)
- **Custom Positioning**: Reads `position`, `width`, `height` from YAML
- **Live Config Reload**: F5 refresh reloads config without server restart
- **Session Persistence**: UI state (current level) persists across refreshes

**Design Principle**: The View is **decoupled from the Model**. It only reads from `HWGraph` and does not modify it.

---

## Component Details

### Model: `HWNode` and Subclasses

```python
HWNode (Abstract Base Class)
├── node_id: str          # Unique identifier
├── node_type: str        # "subsystem", "ip", "module"
├── parent: str           # Parent node ID
└── attributes: Dict      # Custom attributes (position, width, height, etc.)

SubsystemNode
├── Inherits from HWNode
└── node_type = "subsystem"

IPNode
├── Inherits from HWNode
└── node_type = "ip"

ModuleNode
├── Inherits from HWNode
└── node_type = "module"
```

**Example Usage**:
```python
subsystem = SubsystemNode("ISP_TOP")
subsystem.set_attribute("position", {"x": 400, "y": 600})
subsystem.set_attribute("width", 900)
```

---

### Model: `HWGraph`

**Core Data Structure**: Uses `networkx.DiGraph` for graph representation.

**Key Methods**:

| Method | Description |
|--------|-------------|
| `add_subsystem(name)` | Creates a SubsystemNode |
| `add_ip(name, parent_id)` | Creates an IPNode under a subsystem |
| `add_module(name, parent_id)` | Creates a ModuleNode under an IP |
| `add_connection(src, dst, edge_type)` | Adds a directed edge |
| `get_subsystems()` | Returns all subsystem IDs |
| `get_ips_in_subsystem(subsystem_id)` | Returns IPs in a subsystem |
| `get_node(node_id)` | Retrieves a HWNode by ID |
| `to_cytoscape_elements()` | Exports graph to Cytoscape format |

**Example**:
```python
graph = HWGraph()
graph.add_subsystem("ISP_TOP")
graph.add_ip("CSIS", parent_id="ISP_TOP")
graph.add_connection("CSIS", "BYRP", edge_type="data")
```

---

### Controller: Configuration Loaders

#### `ArchLoader`

**Input**: `arch.yaml`

```yaml
subsystems:
  ISP_TOP:
    position: {x: 400, y: 600}
    width: 900
    height: 2400
    ips:
      CSIS:
        position: {x: 350, y: 300}
        width: 550
        height: 280
        modules:
          - name: DC-PHY
            position: {x: 80, y: 100}
```

**Logic**:
1. Parse YAML file
2. For each subsystem:
   - Create `SubsystemNode`
   - Set attributes (position, width, height)
3. For each IP in subsystem:
   - Create `IPNode` with parent reference
   - Set attributes
4. For each module in IP:
   - Create `ModuleNode` with parent reference

---

#### `ScenarioLoader`

**Input**: `scenario.json`

```json
{
  "connections": [
    {"from": "ISP_TOP", "to": "DISP_TOP"},
    {"from": "CSIS", "to": "BYRP"},
    {"from": "DC-PHY", "to": "CSIS LINK"}
  ]
}
```

**Logic**:
1. Parse JSON file
2. For each connection:
   - Add directed edge in `HWGraph`
   - Optionally set edge type/metadata

---

### View: Dash Visualization

#### Component Structure

```python
DashApp
├── __init__(hw_graph)      # Initialize with Model
├── _get_stylesheet()        # CSS styling for nodes/edges
├── _get_preset_positions()  # Read positions from YAML
├── _get_initial_elements()  # Generate Cytoscape elements
├── _apply_level_filter()    # Apply visibility based on level
├── _setup_layout()          # Define HTML layout
├── _setup_callbacks()       # Handle user interactions
└── run()                    # Start web server
```

#### User Interaction Flow

```
User clicks "Level 2" button
         ↓
Callback triggered (Input: btn-level-2.n_clicks)
         ↓
Update stored level → dcc.Store(current-level, data=2)
         ↓
Apply level filter → Show subsystems + IPs, hide modules
         ↓
Return updated elements → Update hw-graph.elements
         ↓
Cytoscape re-renders graph
```

#### Page Refresh Flow

```
User presses F5
         ↓
dcc.Location detects pathname change
         ↓
Callback triggered (Input: url.pathname)
         ↓
Reload config files (arch.yaml, scenario.json)
         ↓
Recreate HWGraph from updated configs
         ↓
Read stored level from session storage
         ↓
Apply level filter with stored level
         ↓
Return fresh elements with preserved UI state
```

---

## Data Flow

### Initialization Flow

```
main.py starts
     ↓
Create HWGraph (Model)
     ↓
ArchLoader.load_from_file("arch.yaml", graph)
     ↓ (Controller populates Model)
ScenarioLoader.load_from_file("scenario.json", graph)
     ↓
Create DashApp(graph) (View reads Model)
     ↓
app.run(debug=True)
```

### Runtime Data Flow

```
┌──────────────┐
│ Config Files │
│ (arch.yaml,  │
│ scenario.json)│
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Controllers  │ ◄── Load & Parse
│ (Loaders)    │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│    Model     │ ◄── Store Nodes & Edges
│  (HWGraph)   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│     View     │ ◄── Read & Display
│  (DashApp)   │
└──────────────┘
```

**Key Principle**: Data flows **unidirectionally** from Config → Controller → Model → View.

---

## Configuration System

### Architecture Definition (`arch.yaml`)

**Purpose**: Define hardware hierarchy and visual properties.

**Supported Attributes per Node**:
- `position`: `{x, y}` coordinates
- `width`: Node width in pixels
- `height`: Node height in pixels

**Coordinate System**:
- **Subsystems**: Absolute coordinates on canvas
- **IPs**: Relative to parent subsystem center
- **Modules**: Relative to parent IP center

**Recommended Spacing** (see `COORDINATE_GUIDE.md`):
- Subsystems: 1100px horizontal spacing
- IPs: 700px vertical spacing within subsystem
- Modules: 150px horizontal spacing within IP

---

### Scenario Definition (`scenario.json`)

**Purpose**: Define data flow connections.

**Structure**:
```json
{
  "connections": [
    {"from": "source_node_id", "to": "target_node_id"}
  ]
}
```

**Connection Types**:
- **Subsystem-to-Subsystem**: High-level data flow (e.g., ISP → Display)
- **IP-to-IP**: Module-level connections (e.g., CSIS → BYRP)
- **Module-to-Module**: Pipeline stages (e.g., BayerDNS → BayerCrop)

---

## Extensibility

### Adding a New View Implementation

The MVC pattern allows **easy swapping of the View layer**.

**Example: Qt-based Desktop View**

```python
# src/view/qt_app.py
from PyQt5.QtWidgets import QApplication
from ..model.hw_graph import HWGraph

class QtApp:
    def __init__(self, hw_graph: HWGraph):
        self.hw_graph = hw_graph
        # Read from hw_graph.nodes_map, hw_graph.graph.edges()
    
    def run(self):
        app = QApplication([])
        # Create Qt widgets to display hw_graph
        app.exec_()

# main.py
from src.view.qt_app import QtApp
# ... load graph as before ...
app = QtApp(hw_graph)
app.run()
```

**No changes needed** to Model or Controller!

---

### Adding a New Model Backend

**Example: Database-backed Model**

```python
# src/model/hw_graph_db.py
import sqlalchemy
from .hw_graph import HWGraph

class HWGraphDB(HWGraph):
    def __init__(self, db_connection):
        super().__init__()
        self.db = db_connection
    
    def add_subsystem(self, name):
        node = super().add_subsystem(name)
        # Also save to database
        self.db.execute("INSERT INTO nodes ...")
        return node
```

**Controllers and Views** remain unchanged!

---

### Adding Custom Node Attributes

**1. Update `arch.yaml`**:
```yaml
ISP_TOP:
  position: {x: 400, y: 600}
  power_domain: "PD_ISP"  # New attribute
  clock_freq: 800          # New attribute
```

**2. Load in Controller**:
```python
# arch_loader.py
subsystem_node.set_attribute('power_domain', data.get('power_domain'))
subsystem_node.set_attribute('clock_freq', data.get('clock_freq'))
```

**3. Access in View**:
```python
# dash_app.py
node = self.hw_graph.get_node("ISP_TOP")
power_domain = node.get_attribute('power_domain')
# Display in tooltip or info panel
```

---

### Adding New Visualization Features

**Example: Performance Simulation Overlay**

```python
# src/controller/performance_simulator.py
class PerformanceSimulator:
    def __init__(self, hw_graph: HWGraph):
        self.hw_graph = hw_graph
    
    def run_simulation(self, workload):
        # Calculate bandwidth, latency for each node
        for node_id in self.hw_graph.nodes_map:
            node = self.hw_graph.get_node(node_id)
            # Compute metrics...
            node.set_attribute('bandwidth_usage', 0.75)
            node.set_attribute('latency_ms', 12.5)

# dash_app.py - Update visualization
def _get_stylesheet(self):
    # Color nodes by bandwidth_usage
    node = self.hw_graph.get_node(node_id)
    usage = node.get_attribute('bandwidth_usage', 0)
    color = self._get_heatmap_color(usage)
    # Apply to node style...
```

---

## Visualization Layer

### Cytoscape.js Integration

**Node Styling**:
- **Subsystems**: Large dashed boxes (900×2400px default)
- **IPs**: Solid rectangles (550×280px default)
- **Modules**: Small rounded boxes (80×40px default)

**Edge Styling**:
- **Subsystem-level**: Blue arrows
- **IP-level**: Green arrows  
- **Module-level**: Orange arrows

### Level-based Visibility

| Level | Visible Nodes | Visible Edges |
|-------|--------------|---------------|
| 1 | Subsystems | Subsystem ↔ Subsystem |
| 2 | Subsystems + IPs | Subsystem ↔ Subsystem, IP ↔ IP |
| 3 | All (Subsystems + IPs + Modules) | All connections |

**Implementation**: CSS classes (`collapsed`, `hidden`) control visibility.

---

### Session State Persistence

**Technology**: `dcc.Store` with `storage_type='session'`

**Persisted Data**:
- `current-level`: Active visualization level (1, 2, or 3)

**Lifecycle**:
- **Stored**: When user clicks level button
- **Retrieved**: On page refresh (F5)
- **Cleared**: When browser tab is closed

**Benefit**: Users can modify `arch.yaml`, press F5, and see updated layout **without losing their current view level**.

---

## Future Enhancements

### Planned Features

1. **Simulation Engine**
   - Performance modeling (bandwidth, latency)
   - Power consumption estimation
   - Timing analysis

2. **Interactive Editing**
   - Drag-and-drop node repositioning
   - In-browser architecture editing
   - Export edited layout to YAML

3. **Advanced Visualization**
   - Heatmaps (bandwidth usage, power, temperature)
   - Animation (data flow visualization)
   - Timeline view (scenario playback)

4. **Multi-format Export**
   - SVG, PNG export
   - JSON export for external tools
   - Integration with Verilog/SystemVerilog

5. **Collaboration Features**
   - Multi-user editing
   - Version control integration
   - Comment/annotation system

---

## Conclusion

MMIP Simulator is designed with **flexibility**, **extensibility**, and **maintainability** as core principles. The **strict MVC separation** ensures that:

- The **Model** can be reused with different UIs (Web, Desktop, CLI)
- The **View** can be swapped without touching business logic
- The **Controller** can support new configuration formats

This architecture supports the project's goal of being a **scalable tool for SoC multimedia IP architecture design and analysis**.

---

## References

- [NetworkX Documentation](https://networkx.org/)
- [Dash Cytoscape Documentation](https://dash.plotly.com/cytoscape)
- [MVC Pattern](https://en.wikipedia.org/wiki/Model%E2%80%93view%E2%80%93controller)
