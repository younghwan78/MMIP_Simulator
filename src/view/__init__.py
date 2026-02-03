"""
View package - User interface components

This package contains the View layer of the MVC architecture.
Views present data to users and handle user interactions,
reading from the Model but never modifying it directly.
"""

from .dash_app import DashApp

__all__ = [
    'DashApp',
]
