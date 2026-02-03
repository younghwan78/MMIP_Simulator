"""
Model package - Hardware graph data structures

This package contains the Model layer of the MVC architecture.
It defines pure data structures and business logic, independent of
any View or Controller implementation.
"""

from .hw_graph import HWGraph
from .hw_node import HWNode, SubsystemNode, IPNode, ModuleNode

__all__ = [
    'HWGraph',
    'HWNode',
    'SubsystemNode',
    'IPNode',
    'ModuleNode',
]
