# core/assistant.py
import os
import threading
import time
from datetime import datetime
from tkinter import messagebox, simpledialog

from .voice_engine import VoiceEngine
from .gui_manager import GUIManager
from .memoria_integration import MemoriaIntegration
# Fixed: Import ConfigManager properly
from utils.config import ConfigManager
from features import (
    ProductivityManager, LearningEngine, AutomationEngine,
    CalendarSync, CommunicationManager, WebIntegration,
    ComputerVision, SmartHomeManager
)


class HiJammePro:
    """Main HiJammePro Assistant Class"""

    def __init__(self):
        self.setup_directories()

        # Load user preferences FIRST (fixed to use ConfigManager)
        self.user_prefs = ConfigManager.get_user_preferences()
        self.assistant_name = self.user_prefs.get("name", "Jamme")
        self.location = self.user_prefs.get("location", "Delhi")

        # Initialize memoria integration (fixed: local handling, no module flag)
        self.memoria = None
        memoria_available = True
        try:
            self.memoria = MemoriaIntegration()
        except ImportError as e:
            if "memoria" in str(e).lower() or "memoryvault" in str(e).lower():
                print("❌ Memoria import error. Running without advanced memory features.")
                print("💡 Install a compatible memory package or use the stub implementation.")
            memoria_available = False
            self.memoria = None  # Ensure None

        # Initialize core systems
        self.voice = VoiceEngine()
        self.gui = GUIManager(self)

        # Initialize feature modules (pass self)
        self.features = {
            'productivity': ProductivityManager(self),
            'learning': LearningEngine(self),
            'automation': AutomationEngine(self),
            'calendar': CalendarSync(self),
            'communication': CommunicationManager(self),
            'web': WebIntegration(self),
            'vision': ComputerVision(self),
            'smart_home': SmartHomeManager(self)
        }

        self.is_running = False
        self.current_user = None

    # -------------------------------------------------------------------------
    # Setup and Configuration
    # -------------------------------------------------------------------------
    def setup_directories(self):
        """Ensure required data directories exist."""
        ConfigManager.ensure_directories()  # Use ConfigManager for consistency

    def first_time_setup(self):
        """First-time user setup with custom assistant name and location."""
        messagebox.showinfo(
            "Welcome to Hi Jamme Pro",
            "Welcome! Let's personalize your AI assistant.\n\n"
            "You can give me any name you like - I'll be your personal assistant!"
        )

        # Ask user to name the assistant
        assistant_name = simpledialog.askstring(
            "Name Your Assistant",
            "What would you like to name me?\n\nExamples: Chitti, Jarvis, Friday, Alexa, etc.",
            initialvalue="Jamme"
        )
        if not assistant_name or not assistant_name.strip():
            assistant_name = "Jamme"
        assistant_name = assistant_name.strip()

        # Ask for location
        location = simpledialog.askstring(
            "Your Location",
            f"Hi, I'm {assistant_name}! 🌟\n\nWhere are you located? (For weather and local information)",
            initialvalue="Delhi"
        )
        if not location or not location.strip():
            location = "Delhi"
        location = location.strip()

        # Save preferences (fixed to use ConfigManager)
        self.user_prefs = {
            "name": assistant_name,
            "location": location,
            "voice_speed": 165,
            "theme": "dark",
            "setup_date": datetime.now().isoformat(),
            "setup_complete": True
        }

        # Save using config manager
        ConfigManager.save_user_preferences(self.user_prefs)

        # Assign for runtime use
        self.assistant_name = assistant_name
        self.location = location

        # Show welcome message
        welcome_message = (
            f"Perfect! From now on, I'm {assistant_name}! 🎉\n\n"
            f"Ready to assist you in {location}. You can always change these settings later.\n\n"
            f"Say 'Hi {assistant_name}' to get started!"
        )
        messagebox.showinfo(f"Welcome {assistant_name}", welcome_message)

        # Log setup event in memoria (if available)
        if self.memoria:
            self.memoria.add_memory(
                content=f"User named the assistant '{assistant_name}' and set location to '{location}'",
                memory_type="system_event",
                source="setup"
            )

        # Voice welcome
        self.voice.speak(f"Hello! I'm {assistant_name}, your all-round voice assistant. Say Hi {assistant_name} to get started!")

    # -------------------------------------------------------------------------
    # Runtime and Event Loop
    # -------------------------------------------------------------------------
    def run(self):
        """Start the assistant main loop."""
        self.is_running = True

        # Run first-time setup if needed
        if not self.user_prefs.get("setup_complete", False):
            self.first_time_setup()

        # Start voice recognition in background
        threading.Thread(target=self.voice_loop, daemon=True).start()

        # Initialize features
        self.start_features()

        # Start GUI (blocking)
        self.gui.run()

        # Cleanup after GUI closes
        self.shutdown()

    def start_features(self):
        """Initialize all feature modules."""
        for name, feature in self.features.items():
            try:
                if hasattr(feature, "initialize"):
                    feature.initialize()
                print(f"✅ {name.replace('_', ' ').title()} initialized")
            except Exception as e:
                print(f"❌ Failed to initialize {name}: {e}")

    def voice_loop(self):
        """Main voice recognition loop with dynamic wake word."""
        while self.is_running:
            try:
                command = self.voice.listen()
                if command:
                    wake_word = f"hi {self.assistant_name.lower()}"
                    if wake_word in command.lower():
                        processed_command = command.lower().replace(wake_word, "").strip()
                        if processed_command:
                            self.process_command(processed_command)
                    else:
                        self.process_direct_command(command)
                time.sleep(0.1)
            except Exception as e:
                print(f"Voice loop error: {e}")
                time.sleep(1)

    def process_direct_command(self, command):
        """Handle commands that don't require the wake word."""
        direct_commands = [
            'stop', 'exit', 'quit', 'goodbye', 'bye',
            'thank you', 'thanks', 'hello', 'hey'
        ]
        if any(cmd in command.lower() for cmd in direct_commands):
            self.process_command(command)

    def process_command(self, cmd):
        """Process voice commands through feature modules."""
        cmd_lower = cmd.lower()

        # Personalized greeting handling
        if any(word in cmd_lower for word in ["hello", "hi", "hey", "greetings"]):
            greeting = f"Hello! I'm {self.assistant_name}, your personal assistant. How can I help you today?"
            self.voice.speak(greeting)
            return

        # Log command (if memoria available)
        if self.memoria:
            self.memoria.add_memory(content=cmd_lower, memory_type="command", source="voice")

        # Try feature processors
        response = None
        for feature_name in ['automation', 'productivity', 'calendar', 'communication', 'smart_home', 'learning']:
            if feature_name in self.features:
                try:
                    processor = self.features[feature_name]
                    if hasattr(processor, "can_handle") and processor.can_handle(cmd_lower):
                        response = processor.handle_command(cmd_lower)
                        if response:
                            break
                except Exception as e:
                    print(f"Processor {feature_name} error: {e}")

        if response:
            self.voice.speak(response)
            if self.memoria:
                self.memoria.log_conversation(cmd_lower, response)
        else:
            # Default response
            default_response = f"I'm not sure how to help with that. Try saying 'Hi {self.assistant_name}' and asking about reminders, calendar, or smart home control."
            self.voice.speak(default_response)
            if self.memoria:
                self.memoria.log_conversation(cmd_lower, default_response)

    # -------------------------------------------------------------------------
    # Memory / Logging via Memoria
    # -------------------------------------------------------------------------
    def add_memory(self, content, memory_type="general", source="user", **kwargs):
        if self.memoria:
            return self.memoria.add_memory(content, memory_type, source, **kwargs)

    def search_memories(self, query, limit=10):
        if self.memoria:
            return self.memoria.search_memories(query, limit)
        return []

    def log_conversation(self, user_message, assistant_response):
        if self.memoria:
            self.memoria.log_conversation(user_message, assistant_response)

    def log_activity(self, activity_type, details):
        if self.memoria:
            self.memoria.log_activity(activity_type, details)

    # -------------------------------------------------------------------------
    # Context and Shutdown
    # -------------------------------------------------------------------------
    def get_context(self):
        """Return context for personalization."""
        try:
            recent = self.memoria.search_memories("recent commands", limit=5) if self.memoria else []
        except Exception:
            recent = []
        return {
            'user': self.current_user,
            'time': time.strftime("%H:%M"),
            'date': time.strftime("%Y-%m-%d"),
            'location': self.location,
            'recent_commands': recent
        }

    def shutdown(self):
        """Graceful shutdown."""
        self.is_running = False
        for feature in self.features.values():
            try:
                if hasattr(feature, "shutdown"):
                    feature.shutdown()
            except Exception as e:
                print(f"Shutdown error for {feature.__class__.__name__}: {e}")

        if self.memoria:
            try:
                if hasattr(self.memoria, "close"):
                    self.memoria.close()
            except Exception as e:
                print(f"Memoria shutdown error: {e}")