# features/settings_manager.py - New file for settings management
import tkinter as tk
from tkinter import simpledialog, messagebox

class SettingsManager:
    """Manage user settings including assistant name"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        
    def change_assistant_name(self):
        """Change assistant name dialog"""
        new_name = simpledialog.askstring(
            "Change Assistant Name",
            "What would you like to name your assistant?",
            initialvalue=self.assistant.assistant_name
        )
        
        if new_name and new_name.strip():
            new_name = new_name.strip()
            old_name = self.assistant.assistant_name
            
            # Update preferences
            self.assistant.user_prefs["name"] = new_name
            self.assistant.assistant_name = new_name
            save_user_preferences(self.assistant.user_prefs)
            
            # Update GUI
            if hasattr(self.assistant.gui, 'update_assistant_name'):
                self.assistant.gui.update_assistant_name(new_name)
                
            # Log to memory
            self.assistant.memoria.add_memory(
                content=f"User changed assistant name from '{old_name}' to '{new_name}'",
                memory_type="system_event",
                source="settings"
            )
            
            messagebox.showinfo(
                "Name Updated", 
                f"Perfect! From now on, I'm {new_name}!\n\n"
                f"Remember to say 'Hi {new_name}' to activate me."
            )
            
            # Speak confirmation
            self.assistant.voice.speak(f"Hello! I'm now {new_name}, your personal assistant!")
            
            return True
        return False
        
    def change_location(self):
        """Change location dialog"""
        new_location = simpledialog.askstring(
            "Change Location",
            "Update your location for weather and local information:",
            initialvalue=self.assistant.location
        )
        
        if new_location and new_location.strip():
            self.assistant.user_prefs["location"] = new_location.strip()
            self.assistant.location = new_location.strip()
            save_user_preferences(self.assistant.user_prefs)
            
            messagebox.showinfo("Location Updated", f"Location set to {new_location}")
            return True
        return False