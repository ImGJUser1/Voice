# features/__init__.py
"""
Features package for Hi Jamme Pro
Contains all functional modules
"""

# Import all feature classes
from .smart_home import SmartHomeManager
from .productivity import ProductivityManager
from .learning_engine import LearningEngine
from .automation import AutomationEngine
from .calendar_sync import CalendarSync
from .communication import CommunicationManager
from .web_integration import WebIntegration
from .computer_vision import ComputerVision

__all__ = [
    'SmartHomeManager',
    'ProductivityManager',
    'LearningEngine',
    'AutomationEngine',
    'CalendarSync',
    'CommunicationManager',
    'WebIntegration',
    'ComputerVision'
]