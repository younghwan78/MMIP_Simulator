# MMIP Simulator

**Multimedia IP Simulator** - Interactive SoC Hardware Architecture Visualization Tool

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🎯 Overview

MMIP Simulator is a powerful tool for **visualizing and simulating SoC (System on Chip) Multimedia IP architectures**. It provides an interactive web-based interface for exploring hardware hierarchies, data flow connections, and system architecture.

### Key Features

✅ **3-Level Hierarchical Visualization** (Subsystems → IPs → Modules)  
✅ **Interactive Web UI** with zoom, pan, and level controls  
✅ **YAML-based Configuration** for easy architecture definition  
✅ **Live Config Reload** - F5 refreshes layout without server restart  
✅ **Custom Node Positioning** - Define exact positions and sizes in YAML  
✅ **Session State Persistence** - UI state preserved across refreshes  
✅ **MVC Architecture** - Clean separation for easy extensibility  

---

## 📸 Screenshots

**Level 1: Subsystems**
- High-level overview of major hardware blocks

**Level 2: Subsystems + IPs**
- Detailed view showing IP blocks within subsystems

**Level 3: Full Hierarchy**
- Complete view including internal modules

---

## 🏗️ Architecture

Built on **MVC (Model-View-Controller)** pattern for maximum flexibility:

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Model     │     │  Controller  │     │    View     │
│  (HWGraph)  │ ◄── │  (Loaders)   │ ──► │  (DashApp)  │
│             │     │              │     │             │
│ NetworkX    │     │ arch.yaml    │     │ Cytoscape   │
│ SimPy       │     │ scenario.json│     │ Dash        │
└─────────────┘     └──────────────┘     └─────────────┘
```

**See [DESIGN.md](DESIGN.md) for detailed architecture documentation.**

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Git (optional, for version control)

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd mmip_sim

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Application

```bash
python main.py
```

Open your browser and navigate to:  
**http://127.0.0.1:8050**

---

## 📁 Project Structure

```
mmip_sim/
├── config/                    # Configuration files
│   ├── arch.yaml             # Hardware architecture definition
│   ├── scenario.json         # Data flow connections
│   ├── COORDINATE_GUIDE.md   # Positioning reference
│   └── MODULE_PIPELINE_GUIDE.md
├── src/
│   ├── model/                # Data structures (Model)
│   │   ├── hw_node.py        # Node classes (Subsystem, IP, Module)
│   │   └── hw_graph.py       # Graph data structure
│   ├── controller/           # Data loading & processing (Controller)
│   │   ├── arch_loader.py    # Architecture loader
│   │   └── scenario_loader.py # Scenario loader
│   ├── view/                 # User interface (View)
│   │   └── dash_app.py       # Dash web application
│   └── utils/                # Utilities
│       └── logger.py
├── main.py                   # Application entry point
├── requirements.txt          # Python dependencies
├── DESIGN.md                 # Architecture documentation
├── README.md                 # This file
└── .gitignore               # Git ignore rules
```

---

## 📋 Configuration

### Hardware Architecture (`config/arch.yaml`)

Define your hardware hierarchy with custom positioning and sizing:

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
          - name: CSIS LINK
            position: {x: 230, y: 100}
```

**Supported Attributes:**
- `position`: `{x, y}` coordinates on canvas
- `width`: Node width in pixels
- `height`: Node height in pixels

### Data Flow (`config/scenario.json`)

Define connections between nodes:

```json
{
  "connections": [
    {"from": "ISP_TOP", "to": "DISP_TOP"},
    {"from": "CSIS", "to": "BYRP"},
    {"from": "DC-PHY", "to": "CSIS LINK"}
  ]
}
```

---

## 🎨 User Interface

### Level Controls

| Level | Description | Visible Nodes |
|-------|-------------|---------------|
| **Level 1** | High-level view | Subsystems only |
| **Level 2** | Detailed view | Subsystems + IPs |
| **Level 3** | Complete view | All (Subsystems + IPs + Modules) |

### Interactive Features

- **Zoom**: Mouse wheel or pinch gesture
- **Pan**: Click and drag background
- **Level Switch**: Click buttons to change detail level
- **Live Reload**: Press F5 after editing config files

### Session Persistence

Your view level is automatically saved and restored when you refresh the page!

1. Select a level (e.g., Level 2)
2. Edit `arch.yaml` to change layout
3. Press **F5** to reload
4. Your Level 2 view is preserved with updated layout ✅

---

## 🔧 Extending the Simulator

### MVC Design Benefits

The strict MVC separation allows easy extension:

#### ✅ **Swap the View Layer**

Replace Dash with Qt, tkinter, or any other UI framework:

```python
# Example: Qt-based view
from src.view.qt_app import QtApp

graph = HWGraph()
# ... load graph ...
app = QtApp(graph)  # Same Model, different View!
app.run()
```

#### ✅ **Enhance the Model**

Add simulation, performance analysis, or database backends:

```python
class PerformanceSimulator:
    def __init__(self, hw_graph: HWGraph):
        self.graph = hw_graph
    
    def calculate_bandwidth(self):
        # Access Model without touching View/Controller
        for node in self.graph.nodes_map.values():
            # Calculate metrics...
```

#### ✅ **Support New Config Formats**

Add XML, JSON, or database loaders:

```python
class XMLArchLoader:
    @staticmethod
    def load_from_file(filename, hw_graph):
        # Parse XML and populate HWGraph
        # Model and View remain unchanged!
```

**See [DESIGN.md](DESIGN.md#extensibility) for detailed examples.**

---

## 📦 Dependencies

```
simpy>=4.0.1              # Discrete event simulation
networkx>=3.0             # Graph data structures
dash>=2.14.0              # Web application framework
dash-cytoscape>=0.3.0     # Interactive graph visualization
pyyaml>=6.0               # YAML configuration parsing
```

Install all dependencies:
```bash
pip install -r requirements.txt
```

---

## 🤝 Contributing

We welcome contributions! Here's how:

1. **Fork** the repository
2. Create a **feature branch**:
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Commit** your changes:
   ```bash
   git commit -m 'Add amazing feature'
   ```
4. **Push** to the branch:
   ```bash
   git push origin feature/amazing-feature
   ```
5. Open a **Pull Request**

### Development Guidelines

- Follow the **MVC pattern** strictly
- Keep **Model**, **View**, and **Controller** independent
- Write **clear commit messages**
- Update **DESIGN.md** for architectural changes
- Test with different architectures

---

## 🐛 Troubleshooting

### Port Already in Use

If port 8050 is occupied, change it in `main.py`:

```python
dash_app.run(debug=True, host='127.0.0.1', port=8051)
```

### Module Import Errors

Ensure virtual environment is activated:

```bash
# Check if venv is active
which python  # Linux/Mac (should show venv path)
where python  # Windows (should show venv path)
```

### Visualization Not Loading

1. Clear browser cache (Ctrl+F5)
2. Check browser console for errors
3. Verify all dependencies installed:
   ```bash
   pip list
   ```

### Config Not Reloading

After editing `arch.yaml` or `scenario.json`:
1. Press **F5** in browser (not browser refresh button)
2. Check YAML syntax for errors
3. View console output for error messages

---

## 📚 Documentation

- **[DESIGN.md](DESIGN.md)**: Detailed architecture and design patterns
- **[COORDINATE_GUIDE.md](config/COORDINATE_GUIDE.md)**: Layout positioning reference
- **[MODULE_PIPELINE_GUIDE.md](config/MODULE_PIPELINE_GUIDE.md)**: Module pipeline configuration

---

## 🎯 Future Roadmap

- [ ] Performance simulation engine
- [ ] Power consumption analysis
- [ ] Export to SVG/PNG
- [ ] Drag-and-drop editing
- [ ] Multi-scenario comparison
- [ ] Timeline animation
- [ ] Collaboration features

**See [DESIGN.md#future-enhancements](DESIGN.md#future-enhancements) for details.**

---

## 📝 License

MIT License - see LICENSE file for details

---

## 💬 Contact

For questions, issues, or suggestions:
- Open an **Issue** on GitHub
- Submit a **Pull Request**
- Contact the maintainers

---

**Built with ❤️ using Python | NetworkX | Dash | Cytoscape.js**

