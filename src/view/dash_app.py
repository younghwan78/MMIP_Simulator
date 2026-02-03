"""
Dash Cytoscape Visualization
"""
from typing import List, Dict, Any
import dash
from dash import html, dcc, Input, Output, State
import dash_cytoscape as cyto
from ..model.hw_graph import HWGraph


class DashApp:
    """Dash application for HW graph visualization"""
    
    def __init__(self, hw_graph: HWGraph, title: str = "MMIP Simulator"):
        """
        Initialize Dash app with HW graph
        
        Args:
            hw_graph: Hardware graph to visualize
            title: Application title
        """
        self.hw_graph = hw_graph
        self.title = title
        self.app = dash.Dash(__name__)
        self._setup_layout()
        self._setup_callbacks()
    
    def _get_preset_positions(self) -> Dict[str, Dict[str, float]]:
        """
        Get preset node positions - from metadata if available, otherwise auto-calculate
        
        Returns:
            Dictionary mapping node IDs to {x, y} positions
        """
        positions = {}
        
        # Get all nodes
        for node_id, node_data in self.hw_graph.nodes_map.items():
            # Check if position is defined in attributes
            position = node_data.get_attribute('position')
            if position:
                positions[node_id] = position
            else:
                # Auto-calculate position if not defined
                node_type = node_data.node_type
                
                if node_type == 'subsystem':
                    # Default subsystem positions
                    subsystems = list(self.hw_graph.get_subsystems())
                    idx = subsystems.index(node_id) if node_id in subsystems else 0
                    positions[node_id] = {'x': 400 + idx * 1100, 'y': 600}
                    
                elif node_type == 'ip':
                    # Default IP positions (relative within subsystem)
                    parent_subsystem = node_data.parent
                    if parent_subsystem:
                        ips = list(self.hw_graph.get_ips_in_subsystem(parent_subsystem))
                        idx = ips.index(node_id) if node_id in ips else 0
                        positions[node_id] = {'x': 350, 'y': 300 + idx * 700}
                    
                elif node_type == 'module':
                    # Default module positions (relative within IP)
                    parent_ip = node_data.parent
                    if parent_ip:
                        modules = list(self.hw_graph.get_modules_in_ip(parent_ip))
                        idx = modules.index(node_id) if node_id in modules else 0
                        positions[node_id] = {'x': 80 + idx * 150, 'y': 100}
        
        return positions
    
    def _get_stylesheet(self) -> List[Dict[str, Any]]:
        """
        Get Cytoscape stylesheet with rectangle nodes and compound styling
        
        Returns:
            Cytoscape stylesheet configuration
        """
        return [
            # Subsystem nodes (compound/parent) - large when expanded
            {
                'selector': 'node[node_type = "subsystem"]',
                'style': {
                    'shape': 'rectangle',
                    'background-color': '#e8f4f8',
                    'border-width': 3,
                    'border-color': '#4a90e2',
                    'border-style': 'dashed',
                    'label': 'data(label)',
                    'text-valign': 'top',
                    'text-halign': 'center',
                    'font-size': '18px',
                    'font-weight': 'bold',
                    'padding': '70px',
                    'color': '#2c5282',
                    'width': 'data(custom_size.width)',
                    'height': 'data(custom_size.height)'
                }
            },
            # Subsystem nodes when collapsed (Level 1) - small boxes
            {
                'selector': 'node[node_type = "subsystem"].collapsed-subsystem',
                'style': {
                    'width': 200,
                    'height': 120,
                    'padding': '10px',
                    'text-valign': 'center'
                }
            },
            # IP nodes (compound/parent within subsystem)
            {
                'selector': 'node[node_type = "ip"]',
                'style': {
                    'shape': 'rectangle',
                    'background-color': '#ffffff',
                    'border-width': 2,
                    'border-color': '#333333',
                    'border-style': 'solid',
                    'label': 'data(label)',
                    'text-valign': 'top',
                    'text-halign': 'center',
                    'font-size': '14px',
                    'padding': '35px',
                    'width': 'data(custom_size.width)',
                    'height': 'data(custom_size.height)',
                    'color': '#000000'
                }
            },
            # Module nodes (leaf nodes)
            {
                'selector': 'node[node_type = "module"]',
                'style': {
                    'shape': 'rectangle',
                    'background-color': '#fffef0',
                    'border-width': 1,
                    'border-color': '#fbbf24',
                    'border-style': 'solid',
                    'label': 'data(label)',
                    'text-valign': 'center',
                    'text-halign': 'center',
                    'font-size': '11px',
                    'width': 120,
                    'height': 60,
                    'color': '#92400e'
                }
            },
            # Hidden nodes (collapsed)
            {
                'selector': '.collapsed',
                'style': {
                    'display': 'none'
                }
            },
            # Edges - arrows for data flow
            {
                'selector': 'edge',
                'style': {
                    'width': 3,
                    'line-color': '#4a90e2',
                    'target-arrow-color': '#4a90e2',
                    'target-arrow-shape': 'triangle',
                    'curve-style': 'bezier',
                    'arrow-scale': 1.5
                }
            },
            # Module-level edges - thinner orange arrows
            {
                'selector': 'edge[edge_type = "module"]',
                'style': {
                    'width': 2,
                    'line-color': '#f97316',
                    'target-arrow-color': '#f97316',
                    'target-arrow-shape': 'triangle',
                    'curve-style': 'bezier',
                    'arrow-scale': 1.2
                }
            },
            # Hidden edges
            {
                'selector': 'edge.hidden',
                'style': {
                    'display': 'none'
                }
            }
        ]
    
    def _get_initial_elements(self) -> List[Dict[str, Any]]:
        """
        Get initial elements with compound structure (Level 1 - only subsystems visible)
        
        Returns:
            List of Cytoscape elements
        """
        elements = []
        positions = self._get_preset_positions()
        
        # Add nodes with parent relationships for compound structure
        for node_id, data in self.hw_graph.graph.nodes(data=True):
            element = {
                'data': {
                    'id': node_id,
                    'label': node_id,
                    'node_type': data.get('node_type', 'unknown')
                },
                'position': positions.get(node_id, {'x': 0, 'y': 0})
            }
            
            # Add custom size if specified in node attributes
            node = self.hw_graph.get_node(node_id)
            if node:
                width = node.get_attribute('width')
                height = node.get_attribute('height')
                if width or height:
                    element['data']['custom_size'] = {}
                    if width:
                        element['data']['custom_size']['width'] = width
                    if height:
                        element['data']['custom_size']['height'] = height
            
            # Add parent reference for compound nodes
            if data.get('parent'):
                element['data']['parent'] = data['parent']
                # Initially hide all child nodes (Level 1 - only subsystems)
                element['classes'] = 'collapsed'
            
            elements.append(element)
        
        # Add edges
        for src, dst, data in self.hw_graph.graph.edges(data=True):
            edge_element = {
                'data': {
                    'source': src,
                    'target': dst,
                    'id': f"{src}-{dst}"
                },
                'classes': 'hidden'  # Initially hide all edges
            }
            # Add edge type if present
            if 'edge_type' in data:
                edge_element['data']['edge_type'] = data['edge_type']
            elements.append(edge_element)
        
        return elements
    
    def _setup_layout(self) -> None:
        """Setup Dash app layout with Cytoscape component"""
        # Get initial elements
        elements = self._get_initial_elements()
        
        # Define app layout
        self.app.layout = html.Div([
            # Hidden location component for detecting page refresh
            dcc.Location(id='url', refresh=False),
            
            # Store component to hold current level (session storage persists across refreshes)
            dcc.Store(id='current-level', data=1, storage_type='session'),
            
            html.Div([
                html.H1(
                    'MMIP Simulator - Hardware Visualization',
                    style={'textAlign': 'center', 'color': '#2c5282', 'marginBottom': '10px'}
                ),
                html.P(
                    'Interactive SoC Multimedia IP Architecture',
                    style={'textAlign': 'center', 'color': '#666', 'fontSize': '16px'}
                )
            ]),
            
            # Level Control Buttons
            html.Div([
                html.Label('View Level:', style={'fontWeight': 'bold', 'marginRight': '15px', 'fontSize': '16px'}),
                html.Button(
                    'Level 1: Subsystems',
                    id='btn-level-1',
                    n_clicks=0,
                    style={
                        'marginRight': '10px',
                        'padding': '10px 20px',
                        'backgroundColor': '#4a90e2',
                        'color': 'white',
                        'border': 'none',
                        'borderRadius': '5px',
                        'cursor': 'pointer',
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
                    }
                ),
                html.Button(
                    'Level 2: IP Blocks',
                    id='btn-level-2',
                    n_clicks=0,
                    style={
                        'marginRight': '10px',
                        'padding': '10px 20px',
                        'backgroundColor': '#48bb78',
                        'color': 'white',
                        'border': 'none',
                        'borderRadius': '5px',
                        'cursor': 'pointer',
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
                    }
                ),
                html.Button(
                    'Level 3: Modules',
                    id='btn-level-3',
                    n_clicks=0,
                    style={
                        'padding': '10px 20px',
                        'backgroundColor': '#ed8936',
                        'color': 'white',
                        'border': 'none',
                        'borderRadius': '5px',
                        'cursor': 'pointer',
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
                    }
                )
            ], style={
                'textAlign': 'center',
                'marginBottom': '20px',
                'padding': '15px',
                'backgroundColor': '#f7fafc',
                'borderRadius': '8px',
                'border': '2px solid #e2e8f0'
            }),
            
            cyto.Cytoscape(
                id='hw-graph',
                elements=elements,
                layout={
                    'name': 'preset',
                    'fit': False,  # Don't auto-fit to prevent tiny nodes
                    'padding': 50,
                    'animate': True,
                    'animationDuration': 300
                },
                style={
                    'width': '100%',
                    'height': '900px',
                    'border': '2px solid #ddd',
                    'borderRadius': '5px',
                    'backgroundColor': '#f8f9fa'
                },
                stylesheet=self._get_stylesheet(),
                zoom=1.0,  # Fixed zoom level
                pan={'x': 0, 'y': 0},  # Starting pan position
                zoomingEnabled=True,
                userZoomingEnabled=True,
                userPanningEnabled=True,
                boxSelectionEnabled=False
            ),
            
            # Legend
            html.Div([
                html.H3('How to Use', style={'color': '#2c5282', 'marginBottom': '15px'}),
                html.Div([
                    html.P('Use the level buttons above to control the visualization depth:', style={'marginBottom': '10px'}),
                    html.Ul([
                        html.Li('Level 1: View only top-level subsystems (ISP_TOP, DISP_TOP)'),
                        html.Li('Level 2: View subsystems and their IP blocks (CSIS, BYRP, RGBP, DPU, DSI)'),
                        html.Li('Level 3: View complete hierarchy including all internal modules')
                    ], style={'marginLeft': '20px'}),
                    html.Hr(style={'margin': '15px 0'}),
                    html.P('Connection Types:', style={'fontWeight': 'bold', 'marginTop': '15px', 'marginBottom': '10px'}),
                    html.Div([
                        html.Div(style={
                            'width': '50px',
                            'height': '2px',
                            'backgroundColor': '#4a90e2',
                            'display': 'inline-block',
                            'marginRight': '10px',
                            'position': 'relative',
                            'top': '14px'
                        }),
                        html.Span("→ Data Flow Connection (Blue)")
                    ], style={'marginBottom': '10px'}),
                    html.Div([
                        html.Div(style={
                            'width': '50px',
                            'height': '2px',
                            'backgroundColor': '#f97316',
                            'display': 'inline-block',
                            'marginRight': '10px',
                            'position': 'relative',
                            'top': '14px'
                        }),
                        html.Span("→ Module Flow Connection (Orange)")
                    ])
                ], style={'fontSize': '14px', 'color': '#555'})
            ], style={'marginTop': '30px', 'padding': '20px', 'backgroundColor': '#f8f9fa', 'borderRadius': '5px'})
        ], style={
            'fontFamily': 'Arial, sans-serif',
            'padding': '20px',
            'maxWidth': '1400px',
            'margin': '0 auto'
        })
    
    def _setup_callbacks(self) -> None:
        """Setup Dash callbacks for level control"""
        
        @self.app.callback(
            [Output('hw-graph', 'elements'),
             Output('current-level', 'data')],
            [Input('url', 'pathname'),
             Input('btn-level-1', 'n_clicks'),
             Input('btn-level-2', 'n_clicks'),
             Input('btn-level-3', 'n_clicks')],
            [State('hw-graph', 'elements'),
             State('current-level', 'data')]
        )
        def update_level(pathname, n1, n2, n3, current_elements, stored_level):
            """Update visualization based on selected level"""
            ctx =dash.callback_context
            
            if not ctx.triggered:
                # Initial load - use stored level or default to 1
                level = stored_level if stored_level else 1
                elements = self._get_initial_elements()
                # Apply level filtering
                return self._apply_level_filter(elements, level), level
            
            trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
            
            # If URL changed (page refresh), reload config but keep current level
            if trigger_id == 'url':
                from ..model.hw_graph import HWGraph
                from ..controller.arch_loader import ArchLoader
                from ..controller.scenario_loader import ScenarioLoader
                from pathlib import Path
                
                config_dir = Path(__file__).parent.parent.parent / 'config'
                arch_file = config_dir / 'arch.yaml'
                scenario_file = config_dir / 'scenario.json'
                
                self.hw_graph = HWGraph()
                ArchLoader.load_from_file(str(arch_file), self.hw_graph)
                ScenarioLoader.load_from_file(str(scenario_file), self.hw_graph)
                
                # Reload elements but maintain current level
                elements = self._get_initial_elements()
                level = stored_level if stored_level else 1
                return self._apply_level_filter(elements, level), level
            
            # Level button clicks
            button_id = trigger_id
            if button_id == 'btn-level-1':
                level = 1
            elif button_id == 'btn-level-2':
                level = 2
            elif button_id == 'btn-level-3':
                level = 3
            else:
                level = stored_level if stored_level else 1
            
            return self._apply_level_filter(current_elements, level), level
    
    def _apply_level_filter(self, elements, level):
        """Apply level-based visibility filtering to elements"""
        updated_elements = []
        for elem in elements:
            elem_copy = elem.copy()
            
            # Handle nodes
            if 'source' not in elem['data']:  # It's a node
                node_type = elem['data'].get('node_type')
                
                if level == 1:
                    # Show only subsystems with collapsed styling
                    if node_type == 'subsystem':
                        elem_copy['classes'] = 'collapsed-subsystem'
                    else:
                        elem_copy['classes'] = 'collapsed'
                elif level == 2:
                    # Show subsystems and IPs
                    if node_type in ['subsystem', 'ip']:
                        elem_copy['classes'] = ''
                    else:
                        elem_copy['classes'] = 'collapsed'
                else:  # level == 3
                    # Show everything
                    elem_copy['classes'] = ''
            else:  # It's an edge
                # Show/hide edges based on whether both nodes are visible
                src = elem['data']['source']
                dst = elem['data']['target']
                
                # Get source and destination nodes
                src_node = next((e for e in elements if e['data'].get('id') == src), None)
                dst_node = next((e for e in elements if e['data'].get('id') == dst), None)
                
                if src_node and dst_node:
                    src_type = src_node['data'].get('node_type')
                    dst_type = dst_node['data'].get('node_type')
                    
                    # Determine if nodes are visible at current level
                    def is_visible_at_level(node_type, level):
                        if level == 1:
                            return node_type == 'subsystem'
                        elif level == 2:
                            return node_type in ['subsystem', 'ip']
                        else:
                            return True
                    
                    src_visible = is_visible_at_level(src_type, level)
                    dst_visible = is_visible_at_level(dst_type, level)
                    
                    if src_visible and dst_visible:
                        elem_copy['classes'] = ''
                    else:
                        elem_copy['classes'] = 'hidden'
            
            updated_elements.append(elem_copy)
        
        return updated_elements
    
    def run(self, debug: bool = True, host: str = '127.0.0.1', port: int = 8050) -> None:
        """
        Run the Dash application
        
        Args:
            debug: Enable debug mode
            host: Host address
            port: Port number
        """
        print(f"\n{'='*60}")
        print(f"Starting {self.title}")
        print(f"{'='*60}")
        print(f"URL: http://{host}:{port}")
        print(f"Subsystems: {len(self.hw_graph.get_subsystems())}")
        print(f"Total Nodes: {self.hw_graph.get_node_count()}")
        print(f"Connections: {self.hw_graph.get_edge_count()}")
        print(f"{'='*60}")
        print("💡 Use level buttons to control visualization depth")
        print(f"{'='*60}\n")
        
        self.app.run(debug=debug, host=host, port=port)
