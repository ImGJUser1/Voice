# core/__init__.py
"""
Core package for Hi Jamme Pro
Contains main assistant components
"""

from .assistant import HiJammePro
from .memory_manager import MemoryManager
from .voice_engine import VoiceEngine
from .gui_manager import GUIManager
from .settings_manager import SettingsManager
from .memoria_integration import MemoriaIntegration

__all__ = [
    'HiJammePro', 
    'MemoryManager', 
    'VoiceEngine', 
    'GUIManager',
    'SettingsManager',
    'MemoriaIntegration'
]