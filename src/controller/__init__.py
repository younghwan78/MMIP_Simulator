"""
Controller package - Data loading and processing

This package contains the Controller layer of the MVC architecture.
Controllers load configuration files and populate the Model,
acting as stateless data transformers.
"""

from .arch_loader import ArchLoader
from .scenario_loader import ScenarioLoader

__all__ = [
    'ArchLoader',
    'ScenarioLoader',
]
