# utils/__init__.py
"""
Hi Jamme Pro Utilities Package
==============================
Central import point for all utility modules, classes, and constants.
"""

from .config import ConfigManager
from .helpers import Helpers
from .constants import (
    # Application constants
    APP_NAME,
    APP_VERSION,
    APP_DESCRIPTION,
    
    # Directory paths
    DATA_DIR,
    CONFIG_DIR,
    MEMORIES_DIR,
    MODELS_DIR,
    LOGS_DIR,
    BACKUPS_DIR,
    
    # Memory types
    MEMORY_TYPES,
    
    # Voice settings
    DEFAULT_VOICE_RATE,
    DEFAULT_VOICE_VOLUME,
    VOICE_TIMEOUT,
    VOICE_PHRASE_LIMIT,
    
    # MQTT settings
    MQTT_BROKER,
    MQTT_PORT,
    MQTT_TOPIC,
    MQTT_USERNAME,
    MQTT_PASSWORD,
    
    # API keys
    WEATHER_API_KEY,
    NEWS_API_KEY,
    
    # Feature flags
    FEATURE_FLAGS,
    
    # UI themes
    THEMES,
    
    # Animation settings
    ANIMATION_FPS,
    VOICE_VISUALIZATION_RADIUS,
    PULSE_AMPLITUDE,
    WAVE_SPEED,
    
    # Smart home defaults
    DEFAULT_DEVICES,
    
    # Command categories
    COMMAND_CATEGORIES,
    
    # File categories
    FILE_CATEGORIES,
    
    # Privacy levels
    PRIVACY_LEVELS,
    
    # Response templates and functions
    RESPONSE_TEMPLATES,
    get_response_templates,
    get_capabilities_description,
    get_contextual_greeting,
    get_random_response,
    get_learning_response,
    get_error_response
)

__all__ = [
    'ConfigManager',
    'Helpers',
    'APP_NAME',
    'APP_VERSION',
    'APP_DESCRIPTION',
    'DATA_DIR',
    'CONFIG_DIR',
    'MEMORIES_DIR',
    'MODELS_DIR',
    'LOGS_DIR',
    'BACKUPS_DIR',
    'MEMORY_TYPES',
    'DEFAULT_VOICE_RATE',
    'DEFAULT_VOICE_VOLUME',
    'VOICE_TIMEOUT',
    'VOICE_PHRASE_LIMIT',
    'MQTT_BROKER',
    'MQTT_PORT',
    'MQTT_TOPIC',
    'MQTT_USERNAME',
    'MQTT_PASSWORD',
    'WEATHER_API_KEY',
    'NEWS_API_KEY',
    'FEATURE_FLAGS',
    'THEMES',
    'ANIMATION_FPS',
    'VOICE_VISUALIZATION_RADIUS',
    'PULSE_AMPLITUDE',
    'WAVE_SPEED',
    'DEFAULT_DEVICES',
    'COMMAND_CATEGORIES',
    'FILE_CATEGORIES',
    'PRIVACY_LEVELS',
    'RESPONSE_TEMPLATES',
    'get_response_templates',
    'get_capabilities_description',
    'get_contextual_greeting',
    'get_random_response',
    'get_learning_response',
    'get_error_response'
]