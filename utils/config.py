# utils/config.py
import json
import os
from pathlib import Path

class ConfigManager:
    """Configuration management utilities"""
    
    @staticmethod
    def ensure_directories():
        """Ensure all required directories exist"""
        directories = [
            'data/memories',
            'data/config', 
            'data/models',
            'data/backups',
            'data/logs'  # Added logs directory
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
            
    @staticmethod
    def load_config(file_path, default_config=None):
        """Load configuration from JSON file"""
        if default_config is None:
            default_config = {}
            
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (json.JSONDecodeError, Exception) as e:
            print(f"Config load error for {file_path}: {e}")
            pass
            
        return default_config
        
    @staticmethod
    def save_config(file_path, config):
        """Save configuration to JSON file"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Config save error for {file_path}: {e}")
            return False
            
    @staticmethod
    def get_user_preferences():
        """Get user preferences"""
        return ConfigManager.load_config(
            'data/config/user_preferences.json',
            {
                "name": "Jamme",
                "location": "Delhi", 
                "voice_speed": 165,
                "theme": "dark",
                "setup_complete": False
            }
        )
        
    @staticmethod
    def save_user_preferences(prefs):
        """Save user preferences"""
        return ConfigManager.save_config('data/config/user_preferences.json', prefs)

# Create aliases for easy importing
save_user_preferences = ConfigManager.save_user_preferences
load_user_preferences = ConfigManager.get_user_preferences