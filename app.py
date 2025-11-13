# app.py 
import speech_recognition as sr
import pyttsx3
import pywhatkit
import wikipedia
import pyjokes
import datetime
import threading
import tkinter as tk
from tkinter import ttk, Canvas, simpledialog, messagebox
import math
import time
import json
import ssl
import requests
from bs4 import BeautifulSoup
import paho.mqtt.client as mqtt
import sounddevice as sd
import soundfile as sf
import tempfile
import numpy as np
import queue
import warnings
import sqlite3
from pathlib import Path
import shutil
import os

# Import the actual memoria-tool package
try:
    from memoria import MemoryVault, Ingestor, SemanticSearcher, TimelineManager, AIEnhancer
    MEMORIA_AVAILABLE = True
except ImportError:
    print("memoria-tool not installed. Install with: pip install memoria-tool")
    MEMORIA_AVAILABLE = False
    # Create mock classes for fallback
    class MemoryVault:
        def __init__(self, *args, **kwargs): pass
        def add_memory(self, *args, **kwargs): pass
        def search_memories(self, *args, **kwargs): return []
    class Ingestor:
        def __init__(self, *args, **kwargs): pass
        def start_auto_ingestion(self, *args, **kwargs): pass
        def log_conversation(self, *args, **kwargs): pass
        def log_app_activity(self, *args, **kwargs): pass

# Suppress warnings
warnings.filterwarnings("ignore")

# ================= CONFIG & MEMORY =================

CONFIG_FILE = "config.json"
DEVICE_FILE = "devices.json"
MQTT_BROKER = "d96ec815816545f597d2543c6eabb655.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_USER = "GJS0001@proton.me"
MQTT_PASS = "User.0001@"
MQTT_TOPIC = "hijamme/device"
WEATHER_API_KEY = "8222a68f458999eb80c08123cc7ea547"

# Initialize Memory System
if MEMORIA_AVAILABLE:
    # Generate a secure key (in production, use proper key management)
    from cryptography.fernet import Fernet
    encryption_key = Fernet.generate_key()
    
    memory_vault = MemoryVault(
        db_path="hijamme_memory.db",
        key=encryption_key
    )
else:
    memory_vault = MemoryVault()

# ================= AUTO INGESTION SYSTEM =================
class AutoIngestor:
    def __init__(self, memory_system, app_callback=None):
        self.memory = memory_system
        self.app_callback = app_callback
        self.is_monitoring = False
        self.ingestion_settings = self.load_ingestion_settings()
        
    def load_ingestion_settings(self):
        """Load or create default ingestion settings"""
        default_settings = {
            "enabled": True,
            "sources": {
                "file_system": True,
                "browser_history": True,
                "conversations": True,
                "app_activity": True
            },
            "paths": self.get_default_paths(),
            "privacy_consent": False,
            "last_ingestion": None
        }
        
        settings_file = "ingestion_settings.json"
        if os.path.exists(settings_file):
            try:
                with open(settings_file, 'r') as f:
                    return json.load(f)
            except:
                pass
                
        return default_settings
    
    def save_ingestion_settings(self):
        """Save current ingestion settings"""
        settings_file = "ingestion_settings.json"
        try:
            with open(settings_file, 'w') as f:
                json.dump(self.ingestion_settings, f, indent=2)
        except Exception as e:
            print(f"Settings save error: {e}")
    
    def get_default_paths(self):
        """Get sensible default paths for ingestion"""
        home = Path.home()
        default_paths = []
        
        # Common document folders across platforms
        possible_paths = [
            home / "Documents",
            home / "Downloads", 
            home / "Desktop",
        ]
        
        # Only include paths that actually exist
        for path in possible_paths:
            if path.exists():
                default_paths.append(str(path))
                
        return default_paths
    
    def request_privacy_consent(self, app_instance):
        """Request user consent for data ingestion"""
        if self.ingestion_settings["privacy_consent"]:
            return True
            
        consent_message = """
Hi Jamme Memory Enhancement

I can help you remember and organize your digital life by automatically:
• Monitoring your Documents, Downloads, and Desktop folders
• Tracking your browser history (Chrome/Edge/Firefox)
• Remembering your conversations with me
• Learning from your app usage patterns

All data stays 100% private on your device and is encrypted.

Would you like to enable these smart memory features?
        """
        
        result = messagebox.askyesno(
            "Smart Memory Features", 
            consent_message,
            parent=app_instance.root
        )
        
        if result:
            self.ingestion_settings["privacy_consent"] = True
            self.ingestion_settings["enabled"] = True
            self.save_ingestion_settings()
            return True
        else:
            self.ingestion_settings["enabled"] = False
            self.save_ingestion_settings()
            return False
    
    def start_auto_ingestion(self, app_instance):
        """Start all ingestion processes automatically"""
        if not self.ingestion_settings["enabled"]:
            return
            
        if not self.request_privacy_consent(app_instance):
            return
            
        try:
            # Start browser history ingestion
            if self.ingestion_settings["sources"]["browser_history"]:
                threading.Thread(target=self.ingest_browser_history, daemon=True).start()
                
            # Initial one-time ingestion of existing files
            if self.ingestion_settings["sources"]["file_system"]:
                threading.Thread(target=self.initial_ingestion, daemon=True).start()
            
            self.is_monitoring = True
            self.log_ingestion_event("Auto-ingestion started successfully")
            
        except Exception as e:
            self.log_ingestion_event(f"Ingestion startup error: {e}")
    
    def ingest_browser_history(self):
        """Automatically ingest browser history from common browsers"""
        browsers = self.detect_available_browsers()
        
        for browser_name, browser_path in browsers.items():
            try:
                if browser_name == "chrome":
                    self.ingest_chrome_history()
                self.log_ingestion_event(f"Browser history ingested from {browser_name}")
            except Exception as e:
                self.log_ingestion_event(f"Browser {browser_name} ingestion failed: {e}")
    
    def detect_available_browsers(self):
        """Detect which browsers are available on the system"""
        browsers = {}
        
        if os.name == 'nt':  # Windows
            chrome_path = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Default\History")
            if os.path.exists(chrome_path):
                browsers["chrome"] = chrome_path
                
            edge_path = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\History")
            if os.path.exists(edge_path):
                browsers["edge"] = edge_path
                
        elif os.name == 'posix':  # macOS/Linux
            chrome_path = os.path.expanduser("~/.config/google-chrome/Default/History")
            if os.path.exists(chrome_path):
                browsers["chrome"] = chrome_path
                
            firefox_path = os.path.expanduser("~/.mozilla/firefox/")
            if os.path.exists(firefox_path):
                browsers["firefox"] = firefox_path
        
        return browsers
    
    def ingest_chrome_history(self):
        """Ingest Chrome history"""
        try:
            if os.name == 'nt':
                history_path = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Default\History")
            else:
                history_path = os.path.expanduser("~/.config/google-chrome/Default/History")
                
            if not os.path.exists(history_path):
                return
                
            # Copy the history file to avoid locking issues
            temp_path = "chrome_history_temp"
            shutil.copy2(history_path, temp_path)
            
            conn = sqlite3.connect(temp_path)
            cursor = conn.cursor()
            
            # Get recent browsing history
            cursor.execute("""
                SELECT url, title, last_visit_time 
                FROM urls 
                ORDER BY last_visit_time DESC 
                LIMIT 50
            """)
            
            for url, title, visit_time in cursor.fetchall():
                if title and url:
                    memory_content = f"Visited: {title}"
                    # Convert Chrome timestamp to datetime
                    from datetime import datetime, timedelta
                    chrome_epoch = datetime(1601, 1, 1)
                    visit_dt = chrome_epoch + timedelta(microseconds=visit_time)
                    
                    self.memory.add_memory(
                        content=memory_content,
                        timestamp=visit_dt,
                        source="browser_history"
                    )
            
            conn.close()
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
        except Exception as e:
            self.log_ingestion_event(f"Chrome history error: {e}")
    
    def initial_ingestion(self):
        """One-time ingestion of existing files in monitored paths"""
        try:
            for path in self.ingestion_settings["paths"]:
                self.ingest_existing_files(path)
                
            self.ingestion_settings["last_ingestion"] = datetime.datetime.now().isoformat()
            self.save_ingestion_settings()
            self.log_ingestion_event("Initial file ingestion completed")
        except Exception as e:
            self.log_ingestion_event(f"Initial ingestion error: {e}")
    
    def ingest_existing_files(self, directory_path):
        """Ingest existing files in a directory"""
        try:
            for root, dirs, files in os.walk(directory_path):
                for file in files[:20]:  # Limit to first 20 files per directory
                    file_path = os.path.join(root, file)
                    self.ingest_file(file_path)
        except Exception as e:
            self.log_ingestion_event(f"Directory ingestion error for {directory_path}: {e}")
    
    def ingest_file(self, file_path):
        """Ingest a single file into memory"""
        try:
            if not os.path.isfile(file_path):
                return
                
            file_stat = os.stat(file_path)
            file_size = file_stat.st_size
            
            # Skip files that are too large
            if file_size > 5 * 1024 * 1024:  # 5MB limit
                return
                
            file_ext = os.path.splitext(file_path)[1].lower()
            file_name = os.path.basename(file_path)
            
            # Only process certain file types
            supported_extensions = ['.txt', '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.jpg', '.png']
            if file_ext not in supported_extensions:
                return
            
            memory_content = f"File: {file_name}"
            
            self.memory.add_memory(
                content=memory_content,
                timestamp=datetime.datetime.fromtimestamp(file_stat.st_mtime),
                source="file_system"
            )
            
        except Exception as e:
            pass  # Silent fail for file errors
    
    def log_conversation(self, user_message, assistant_response):
        """Log conversations to memory"""
        if not self.ingestion_settings["sources"]["conversations"]:
            return
            
        try:
            conversation_content = f"User: {user_message}\nAssistant: {assistant_response}"
            
            self.memory.add_memory(
                content=conversation_content,
                timestamp=datetime.datetime.now(),
                source="conversation"
            )
        except Exception as e:
            self.log_ingestion_event(f"Conversation logging error: {e}")
    
    def log_app_activity(self, activity_type, details):
        """Log application activities to memory"""
        if not self.ingestion_settings["sources"]["app_activity"]:
            return
            
        try:
            self.memory.add_memory(
                content=f"App Activity: {activity_type} - {details}",
                timestamp=datetime.datetime.now(),
                source="app_activity"
            )
        except Exception as e:
            self.log_ingestion_event(f"Activity logging error: {e}")
    
    def log_ingestion_event(self, message):
        """Log ingestion system events"""
        try:
            if self.app_callback:
                self.app_callback(f"Memory System: {message}")
        except:
            pass
    
    def stop_ingestion(self):
        """Stop all ingestion processes"""
        self.is_monitoring = False
        self.log_ingestion_event("Ingestion stopped")
    
    def get_ingestion_stats(self):
        """Get statistics about ingested data"""
        try:
            return {
                "status": "active" if self.is_monitoring else "inactive",
                "sources_active": self.ingestion_settings["sources"],
                "monitored_paths": len(self.ingestion_settings["paths"]),
                "last_ingestion": self.ingestion_settings["last_ingestion"]
            }
        except Exception as e:
            return {"error": str(e)}

# Initialize Auto Ingestion System
ingestor = AutoIngestor(memory_vault)

# ================= INIT =================
recognizer = sr.Recognizer()
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id if len(voices) > 1 else voices[0].id)
engine.setProperty('rate', 165)

# Audio recording variables
audio_queue = queue.Queue()
is_recording = False

# Load user preferences
def load_user_preferences():
    """Load user preferences"""
    try:
        # For now, use simple file-based preferences
        if os.path.exists("user_preferences.json"):
            with open("user_preferences.json", 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Preferences load error: {e}")
    
    # Default preferences
    return {"name": "Jamme", "location": "Delhi", "voice_speed": 165, "theme": "dark"}

def save_user_preferences(prefs):
    """Save user preferences"""
    try:
        with open("user_preferences.json", 'w') as f:
            json.dump(prefs, f, indent=2)
    except Exception as e:
        print(f"Preferences save error: {e}")

# Load Devices with error handling
def load_devices():
    default_devices = {"Light": "OFF", "Fan": "OFF"}
    try:
        if os.path.exists(DEVICE_FILE):
            with open(DEVICE_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
    except (json.JSONDecodeError, Exception) as e:
        print(f"Devices load error: {e}, using defaults")
    return default_devices

def save_devices():
    try:
        with open(DEVICE_FILE, "w") as f:
            json.dump(devices, f, indent=4)
    except Exception as e:
        print(f"Save devices error: {e}")

devices = load_devices()
user_prefs = load_user_preferences()

# MQTT Setup
mqtt_client = mqtt.Client()
mqtt_client.tls_set(tls_version=ssl.PROTOCOL_TLS)
mqtt_client.username_pw_set(MQTT_USER, MQTT_PASS)

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode().upper()
        for dev in list(devices.keys()):
            if dev.upper() in payload:
                state = "ON" if "ON" in payload else "OFF"
                devices[dev] = state
                save_devices()
                if app and hasattr(app, "refresh_devices"):
                    app.refresh_devices()
    except Exception as e:
        print(f"MQTT message error: {e}")

mqtt_client.on_message = on_message
try:
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.subscribe(MQTT_TOPIC)
    mqtt_client.loop_start()
    print("MQTT Connected successfully")
except Exception as e:
    print(f"MQTT Failed: {e}")

# ================= GUI =================
class HiJammePro:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Hi Jamme 2.0 Pro - With Memory")
        self.root.geometry("800x750")
        self.root.configure(bg="#000000")
        self.root.resizable(False, False)
        
        try:
            self.root.iconbitmap("app_icon.ico")
        except:
            pass

        # Load or setup user preferences
        self.user_prefs = load_user_preferences()
        self.assistant_name = self.user_prefs.get("name", "Jamme")
        self.location = self.user_prefs.get("location", "Delhi")
        
        # First-time setup
        if "setup_date" not in self.user_prefs:
            self.first_time_setup()

        # Tabs
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)
        self.voice_tab = tk.Frame(self.tabs, bg="#000000")
        self.devices_tab = tk.Frame(self.tabs, bg="#000000")
        self.memory_tab = tk.Frame(self.tabs, bg="#000000")
        self.tabs.add(self.voice_tab, text="Voice Assistant")
        self.tabs.add(self.devices_tab, text="Smart Devices")
        self.tabs.add(self.memory_tab, text="Memory")

        self.setup_voice_tab()
        self.setup_devices_tab()
        self.setup_memory_tab()
        self.refresh_devices()
        self.refresh_memory_view()
        
        # Start voice loop and auto-ingestion
        threading.Thread(target=self.voice_loop, daemon=True).start()
        threading.Timer(3.0, self.start_auto_ingestion).start()

    def first_time_setup(self):
        """First-time user setup"""
        name = simpledialog.askstring("Name Your Assistant", "Please name me:", initialvalue="Jamme")
        location = simpledialog.askstring("Your Location", "City for weather (e.g., Mumbai):", initialvalue="Delhi")
        
        self.user_prefs = {
            "name": name or "Jamme",
            "location": location or "Delhi",
            "voice_speed": 165,
            "theme": "dark",
            "setup_date": datetime.datetime.now().isoformat()
        }
        
        save_user_preferences(self.user_prefs)
        self.assistant_name = self.user_prefs["name"]
        self.location = self.user_prefs["location"]
        
        # Log first interaction to memory
        if MEMORIA_AVAILABLE:
            memory_vault.add_memory(
                content=f"User initialized assistant named {self.assistant_name} in {self.location}",
                timestamp=datetime.datetime.now(),
                source="system_event"
            )

    def start_auto_ingestion(self):
        """Start the auto-ingestion system"""
        ingestor.start_auto_ingestion(self)
        self.update_ingestion_status()
        self.update_ingestion_stats()

    # ========== MEMORY TAB ==========
    def setup_memory_tab(self):
        """Enhanced memory tab with ingestion controls"""
        tk.Label(self.memory_tab, text="Memory & Knowledge Base", font=("Segoe UI", 20, "bold"), 
                fg="#00ff88", bg="#000000").pack(pady=15)
        
        # Memory status frame
        status_frame = tk.Frame(self.memory_tab, bg="#000000")
        status_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.memory_status = tk.Label(status_frame, text="🟢 Memory System: Active", 
                                     font=("Segoe UI", 12, "bold"), fg="#00ff88", bg="#000000")
        self.memory_status.pack(side=tk.LEFT)
        
        self.ingestion_status = tk.Label(status_frame, text="🔴 Auto-Ingestion: Inactive", 
                                       font=("Segoe UI", 10), fg="#ff4444", bg="#000000")
        self.ingestion_status.pack(side=tk.RIGHT)
        
        # Ingestion control frame
        control_frame = tk.Frame(self.memory_tab, bg="#000000")
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(control_frame, text="🔍 Search Memory", command=self.search_memory,
                 bg="#0044aa", fg="white", font=("Segoe UI", 10, "bold"), width=15).grid(row=0, column=0, padx=5)
        tk.Button(control_frame, text="📊 Memory Stats", command=self.show_memory_stats,
                 bg="#0088aa", fg="white", font=("Segoe UI", 10, "bold"), width=15).grid(row=0, column=1, padx=5)
        tk.Button(control_frame, text="⚙️ Ingestion Settings", command=self.show_ingestion_settings,
                 bg="#aa8800", fg="white", font=("Segoe UI", 10, "bold"), width=15).grid(row=0, column=2, padx=5)
        tk.Button(control_frame, text="🔄 Refresh All", command=self.refresh_memory_display,
                 bg="#00aa44", fg="white", font=("Segoe UI", 10, "bold"), width=15).grid(row=0, column=3, padx=5)
        
        # Memory view with tabs
        notebook = ttk.Notebook(self.memory_tab)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Recent memories tab
        recent_frame = tk.Frame(notebook, bg="#000000")
        notebook.add(recent_frame, text="Recent Memories")
        
        self.memory_tree = ttk.Treeview(recent_frame, columns=("type", "time"), show="headings", height=10)
        self.memory_tree.heading("type", text="Memory Type")
        self.memory_tree.heading("time", text="Timestamp")
        self.memory_tree.column("type", width=150)
        self.memory_tree.column("time", width=200)
        self.memory_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Ingestion stats tab
        stats_frame = tk.Frame(notebook, bg="#000000")
        notebook.add(stats_frame, text="Ingestion Stats")
        
        self.stats_text = tk.Text(stats_frame, height=10, bg="#0a0a0a", fg="#00ff88", 
                                 font=("Consolas", 10), wrap=tk.WORD, state="disabled")
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Memory details
        detail_frame = tk.Frame(self.memory_tab, bg="#000000")
        detail_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(detail_frame, text="Memory Details:", font=("Segoe UI", 11, "bold"), 
                fg="#00ff88", bg="#000000").pack(anchor="w")
        
        self.memory_details = tk.Text(detail_frame, height=6, bg="#0a0a0a", fg="#00ff88", 
                                     font=("Consolas", 9), wrap=tk.WORD)
        self.memory_details.pack(fill=tk.BOTH, expand=True)
        
        self.memory_tree.bind("<<TreeviewSelect>>", self.on_memory_select)

    def show_ingestion_settings(self):
        """Show ingestion settings dialog"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Auto-Ingestion Settings")
        settings_window.geometry("500x400")
        settings_window.configure(bg="#000000")
        settings_window.resizable(False, False)
        
        tk.Label(settings_window, text="Auto-Ingestion Settings", font=("Segoe UI", 16, "bold"), 
                fg="#00ff88", bg="#000000").pack(pady=15)
        
        # Enable/disable toggle
        enable_frame = tk.Frame(settings_window, bg="#000000")
        enable_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.ingestion_var = tk.BooleanVar(value=ingestor.ingestion_settings["enabled"])
        tk.Checkbutton(enable_frame, text="Enable Automatic Data Ingestion", 
                      variable=self.ingestion_var, font=("Segoe UI", 11), 
                      fg="#00ff88", bg="#000000", selectcolor="#000000",
                      command=self.toggle_ingestion).pack(anchor="w")
        
        # Sources frame
        sources_frame = tk.LabelFrame(settings_window, text="Data Sources", 
                                     font=("Segoe UI", 12, "bold"), fg="#00ff88", 
                                     bg="#000000", bd=1, relief="solid")
        sources_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.fs_var = tk.BooleanVar(value=ingestor.ingestion_settings["sources"]["file_system"])
        self.browser_var = tk.BooleanVar(value=ingestor.ingestion_settings["sources"]["browser_history"])
        self.conv_var = tk.BooleanVar(value=ingestor.ingestion_settings["sources"]["conversations"])
        self.app_var = tk.BooleanVar(value=ingestor.ingestion_settings["sources"]["app_activity"])
        
        tk.Checkbutton(sources_frame, text="File System Monitoring", variable=self.fs_var,
                      font=("Segoe UI", 10), fg="#00ff88", bg="#000000", selectcolor="#000000").pack(anchor="w", padx=10, pady=5)
        tk.Checkbutton(sources_frame, text="Browser History", variable=self.browser_var,
                      font=("Segoe UI", 10), fg="#00ff88", bg="#000000", selectcolor="#000000").pack(anchor="w", padx=10, pady=5)
        tk.Checkbutton(sources_frame, text="Conversations", variable=self.conv_var,
                      font=("Segoe UI", 10), fg="#00ff88", bg="#000000", selectcolor="#000000").pack(anchor="w", padx=10, pady=5)
        tk.Checkbutton(sources_frame, text="App Activities", variable=self.app_var,
                      font=("Segoe UI", 10), fg="#00ff88", bg="#000000", selectcolor="#000000").pack(anchor="w", padx=10, pady=5)
        
        # Monitored paths
        paths_frame = tk.LabelFrame(settings_window, text="Monitored Paths", 
                                   font=("Segoe UI", 12, "bold"), fg="#00ff88", 
                                   bg="#000000", bd=1, relief="solid")
        paths_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        paths_text = tk.Text(paths_frame, height=4, bg="#0a0a0a", fg="#00ff88", 
                            font=("Consolas", 9), wrap=tk.WORD)
        paths_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for path in ingestor.ingestion_settings["paths"]:
            paths_text.insert(tk.END, f"• {path}\n")
        paths_text.config(state="disabled")
        
        # Buttons
        button_frame = tk.Frame(settings_window, bg="#000000")
        button_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(button_frame, text="Save Settings", command=lambda: self.save_ingestion_settings(settings_window),
                 bg="#00aa55", fg="white", font=("Segoe UI", 10, "bold"), width=12).pack(side=tk.RIGHT, padx=5)
        tk.Button(button_frame, text="Cancel", command=settings_window.destroy,
                 bg="#555555", fg="white", font=("Segoe UI", 10, "bold"), width=12).pack(side=tk.RIGHT, padx=5)

    def toggle_ingestion(self):
        """Toggle ingestion on/off"""
        ingestor.ingestion_settings["enabled"] = self.ingestion_var.get()
        ingestor.save_ingestion_settings()
        
        if self.ingestion_var.get() and not ingestor.is_monitoring:
            self.start_auto_ingestion()
        elif not self.ingestion_var.get() and ingestor.is_monitoring:
            ingestor.stop_ingestion()
        
        self.update_ingestion_status()

    def save_ingestion_settings(self, window):
        """Save ingestion settings"""
        ingestor.ingestion_settings["sources"]["file_system"] = self.fs_var.get()
        ingestor.ingestion_settings["sources"]["browser_history"] = self.browser_var.get()
        ingestor.ingestion_settings["sources"]["conversations"] = self.conv_var.get()
        ingestor.ingestion_settings["sources"]["app_activity"] = self.app_var.get()
        
        ingestor.save_ingestion_settings()
        window.destroy()
        self.update_ingestion_status()

    def update_ingestion_status(self):
        """Update the ingestion status display"""
        status = "🟢 Active" if ingestor.is_monitoring else "🔴 Inactive"
        self.ingestion_status.config(text=f"Auto-Ingestion: {status}")

    def refresh_memory_display(self):
        """Refresh all memory displays"""
        self.refresh_memory_view()
        self.update_ingestion_stats()
        self.update_ingestion_status()

    def update_ingestion_stats(self):
        """Update ingestion statistics display"""
        stats = ingestor.get_ingestion_stats()
        self.stats_text.config(state="normal")
        self.stats_text.delete(1.0, tk.END)
        
        self.stats_text.insert(1.0, "Ingestion Statistics\n")
        self.stats_text.insert(tk.END, "=" * 50 + "\n\n")
        self.stats_text.insert(tk.END, f"Status: {stats.get('status', 'Unknown')}\n")
        self.stats_text.insert(tk.END, f"Monitored Paths: {stats.get('monitored_paths', 0)}\n")
        self.stats_text.insert(tk.END, f"Last Ingestion: {stats.get('last_ingestion', 'Never')}\n\n")
        
        self.stats_text.insert(tk.END, "Active Sources:\n")
        sources = stats.get('sources_active', {})
        for source, active in sources.items():
            status = "✅" if active else "❌"
            self.stats_text.insert(tk.END, f"  {status} {source.replace('_', ' ').title()}\n")
        
        self.stats_text.config(state="disabled")

    def refresh_memory_view(self):
        """Refresh the memory display"""
        self.memory_tree.delete(*self.memory_tree.get_children())
        if not MEMORIA_AVAILABLE:
            self.memory_tree.insert("", tk.END, values=("Memory system unavailable", "Install memoria-tool"))
            return
            
        try:
            # Get recent memories using semantic search
            searcher = SemanticSearcher(memory_vault)
            memories = searcher.query("recent", top_k=20)
            for mem in memories:
                self.memory_tree.insert("", tk.END, values=(
                    mem.get('source', 'Unknown'),
                    mem.get('timestamp', '')[:19] if isinstance(mem.get('timestamp'), str) else str(mem.get('timestamp', ''))[:19]
                ))
        except Exception as e:
            print(f"Memory refresh error: {e}")
            self.memory_tree.insert("", tk.END, values=("Error loading memories", str(e)))

    def on_memory_select(self, event):
        """Show details of selected memory"""
        selection = self.memory_tree.selection()
        if selection:
            item = self.memory_tree.item(selection[0])
            values = item['values']
            self.memory_details.delete(1.0, tk.END)
            self.memory_details.insert(1.0, f"Type: {values[0]}\n")
            self.memory_details.insert(tk.END, f"Time: {values[1]}\n")
            self.memory_details.insert(tk.END, "\n[Memory content available in database]")

    def search_memory(self):
        """Search through memories"""
        if not MEMORIA_AVAILABLE:
            messagebox.showinfo("Memory System", "Install memoria-tool package for memory features")
            return
            
        query = simpledialog.askstring("Search Memory", "Enter search query:")
        if query:
            try:
                searcher = SemanticSearcher(memory_vault)
                results = searcher.query(query, limit=10)
                self.memory_tree.delete(*self.memory_tree.get_children())
                for mem in results:
                    self.memory_tree.insert("", tk.END, values=(
                        mem.get('source', 'Unknown'),
                        mem.get('timestamp', '')[:19] if isinstance(mem.get('timestamp'), str) else str(mem.get('timestamp', ''))[:19]
                    ))
            except Exception as e:
                messagebox.showerror("Search Error", f"Search failed: {e}")

    def show_memory_stats(self):
        """Show memory statistics"""
        if not MEMORIA_AVAILABLE:
            messagebox.showinfo("Memory System", "Install memoria-tool package for memory features")
            return
            
        try:
            # Get basic stats from memory vault
            session = memory_vault.Session()
            from memoria.core import Memory
            total_memories = session.query(Memory).count()
            sources = session.query(Memory.source).distinct().all()
            session.close()
            
            messagebox.showinfo("Memory Statistics", 
                               f"Total Memories: {total_memories}\n"
                               f"Memory Sources: {', '.join([s[0] for s in sources])}")
        except Exception as e:
            messagebox.showerror("Stats Error", f"Could not load statistics: {e}")

    # ========== VOICE TAB ==========
    def setup_voice_tab(self):
        tk.Label(self.voice_tab, text=f"Hi, I'm {self.assistant_name}", font=("Segoe UI", 26, "bold"), fg="#00ff88", bg="#000000").pack(pady=25)
        self.canvas = Canvas(self.voice_tab, width=260, height=260, bg="#000000", highlightthickness=0)
        self.canvas.pack(pady=15)
        self.status = tk.Label(self.voice_tab, text=f"Say 'Hi {self.assistant_name}'", font=("Segoe UI", 12), fg="#00ff88", bg="#000000")
        self.status.pack(pady=8)
        self.log_widget = tk.Text(self.voice_tab, height=10, bg="#0a0a0a", fg="#00ff88", font=("Consolas", 10), state="disabled", wrap=tk.WORD)
        self.log_widget.pack(padx=30, pady=10, fill=tk.BOTH, expand=True)

        self.phase = 0
        self.wave_offset = 0
        self.listening = False
        self.replying = False
        self.error_flash = 0
        self.draw_animation()

    def add_log(self, msg):
        self.log_widget.config(state="normal")
        self.log_widget.insert(tk.END, f"{msg}\n")
        self.log_widget.see(tk.END)
        self.log_widget.config(state="disabled")

    def draw_animation(self):
        self.canvas.delete("all")
        cx, cy = 130, 130
        r = 75
        self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill="#111111", outline="#00ff88", width=5)
        for i in range(8):
            y = cy - 45 + i*13
            self.canvas.create_line(cx-35, y, cx+35, y, fill="#00ff88", width=2)

        if self.error_flash > 0:
            alpha = self.error_flash / 20
            self.canvas.create_oval(cx-r*2*alpha, cy-r*2*alpha, cx+r*2*alpha, cy+r*2*alpha, outline="#ff3366", width=4)
            self.error_flash -= 1

        if self.listening:
            self.wave_listening(cx, cy, r)
        elif self.replying:
            self.ring_replying(cx, cy, r)
        else:
            self.pulse_idle(cx, cy, r)

        self.root.after(16, self.draw_animation)

    def pulse_idle(self, cx, cy, r):
        breath = 0.5 + 0.5 * math.sin(self.phase * 0.03)
        radius = r + breath * 50
        self.canvas.create_oval(cx-radius, cy-radius, cx+radius, cy+radius, outline="#00ff88", width=4, stipple="gray12")
        self.phase += 1

    def wave_listening(self, cx, cy, r):
        self.wave_offset += 0.18
        for i in range(6):
            offset = self.wave_offset + i * 1.3
            radius = (offset % 5) * 28
            alpha = 1 - (offset % 5) / 5
            if alpha > 0:
                self.canvas.create_oval(cx-radius, cy-radius, cx+radius, cy+radius, outline="#00aaff", width=3, dash=(6, 6))

    def ring_replying(self, cx, cy, r):
        t = time.time()
        for i in range(5):
            pulse = (t * 9 + i * 35) % 110
            radius = pulse
            alpha = 1 - pulse / 110
            if alpha > 0:
                self.canvas.create_oval(cx-radius, cy-radius, cx+radius, cy+radius, outline="#00ff88", width=3)

    def set_listening(self, state):
        self.listening = state
        self.replying = False
        self.status.config(text="Listening..." if state else f"Say 'Hi {self.assistant_name}'", fg="#00aaff" if state else "#00ff88")

    def set_replying(self, state):
        self.replying = state
        self.listening = False
        self.status.config(text="Speaking..." if state else f"Say 'Hi {self.assistant_name}'", fg="#00ff88")

    # ========== DEVICES TAB ==========
    def setup_devices_tab(self):
        tk.Label(self.devices_tab, text="Smart Device Control Panel", font=("Segoe UI", 20, "bold"), fg="#00ff88", bg="#000000").pack(pady=15)
        
        self.tree = ttk.Treeview(self.devices_tab, columns=("status"), show="headings", height=8)
        self.tree.heading("status", text="Device Status")
        self.tree.column("status", anchor="center", width=200)
        self.tree.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        btn_frame = tk.Frame(self.devices_tab, bg="#000000")
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="🔛 TURN ON", command=self.turn_on, bg="#00aa55", fg="white", 
                 font=("Segoe UI", 10, "bold"), width=12).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="🔌 TURN OFF", command=self.turn_off, bg="#aa0000", fg="white",
                 font=("Segoe UI", 10, "bold"), width=12).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="➕ ADD DEVICE", command=self.add_device, bg="#0044aa", fg="white",
                 font=("Segoe UI", 10, "bold"), width=12).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="🗑️ REMOVE", command=self.remove_device, bg="#555555", fg="white",
                 font=("Segoe UI", 10, "bold"), width=12).grid(row=1, column=1, padx=5, pady=5)

    def refresh_devices(self):
        self.tree.delete(*self.tree.get_children())
        for name, status in devices.items():
            status_icon = "🟢" if status == "ON" else "🔴"
            self.tree.insert("", tk.END, values=(f"{status_icon} {name} - {status}"))

    def turn_on(self):
        sel = self.tree.focus()
        if not sel: 
            messagebox.showwarning("No Selection", "Please select a device first")
            return
        try:
            item_text = self.tree.item(sel, "values")[0]
            name = item_text.split(" - ")[0].split(" ")[-1]
            mqtt_client.publish(MQTT_TOPIC, f"{name.upper()}_ON")
            devices[name] = "ON"
            save_devices()
            self.refresh_devices()
            
            # Log to memory
            ingestor.log_app_activity("device_control", f"Turned on {name} via GUI")
            
            self.add_log(f"{self.assistant_name}: {name} turned ON")
            self.speak(f"{name} turned on")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to turn on device: {e}")

    def turn_off(self):
        sel = self.tree.focus()
        if not sel: 
            messagebox.showwarning("No Selection", "Please select a device first")
            return
        try:
            item_text = self.tree.item(sel, "values")[0]
            name = item_text.split(" - ")[0].split(" ")[-1]
            mqtt_client.publish(MQTT_TOPIC, f"{name.upper()}_OFF")
            devices[name] = "OFF"
            save_devices()
            self.refresh_devices()
            
            # Log to memory
            ingestor.log_app_activity("device_control", f"Turned off {name} via GUI")
            
            self.add_log(f"{self.assistant_name}: {name} turned OFF")
            self.speak(f"{name} turned off")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to turn off device: {e}")

    def add_device(self):
        name = simpledialog.askstring("Add Device", "Enter device name (e.g., TV, AC, Light):")
        if name and name.strip():
            name = name.strip().title()
            if name not in devices:
                devices[name] = "OFF"
                save_devices()
                self.refresh_devices()
                
                # Log to memory
                ingestor.log_app_activity("device_management", f"Added new device: {name}")
                
                self.add_log(f"Added new device: {name}")
            else:
                messagebox.showwarning("Exists", f"Device '{name}' already exists")
        elif name:
            messagebox.showwarning("Invalid", "Device name cannot be empty")

    def remove_device(self):
        sel = self.tree.focus()
        if not sel: 
            messagebox.showwarning("No Selection", "Please select a device to remove")
            return
        try:
            item_text = self.tree.item(sel, "values")[0]
            name = item_text.split(" - ")[0].split(" ")[-1]
            if messagebox.askyesno("Remove Device", f"Are you sure you want to remove '{name}'?"):
                devices.pop(name, None)
                save_devices()
                self.refresh_devices()
                
                # Log to memory
                ingestor.log_app_activity("device_management", f"Removed device: {name}")
                
                self.add_log(f"Removed device: {name}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to remove device: {e}")

    # ========== VOICE FUNCTIONS ==========
    def speak(self, text):
        self.add_log(f"{self.assistant_name}: {text}")
        self.set_replying(True)
        
        # Log conversation to memory
        if hasattr(self, 'last_user_command'):
            ingestor.log_conversation(self.last_user_command, text)
        
        engine.say(text)
        engine.runAndWait()
        self.set_replying(False)

    def get_weather(self, city):
        try:
            if not WEATHER_API_KEY or WEATHER_API_KEY == "YOUR_OPENWEATHERMAP_API_KEY":
                return "Please set up your weather API key first"
                
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data["cod"] == 200:
                temp = data["main"]["temp"]
                desc = data["weather"][0]["description"]
                humidity = data["main"]["humidity"]
                return f"{temp}°C, {desc} in {city}. Humidity: {humidity}%"
            else:
                return f"Weather not available for {city}"
        except Exception as e:
            return f"Weather service unavailable"

    def audio_callback(self, indata, frames, time, status):
        if status:
            print(status)
        audio_queue.put(indata.copy())

    def record_audio_direct(self, duration=5, sample_rate=16000):
        global is_recording
        try:
            is_recording = True
            self.add_log("🎤 Recording...")
            
            recorded_audio = []
            with sd.InputStream(samplerate=sample_rate, channels=1, dtype='int16', 
                              callback=self.audio_callback, blocksize=1024):
                start_time = time.time()
                while (time.time() - start_time) < duration and is_recording:
                    try:
                        data = audio_queue.get(timeout=1)
                        recorded_audio.append(data)
                    except queue.Empty:
                        continue
            
            if recorded_audio:
                audio_data = np.concatenate(recorded_audio, axis=0)
                return audio_data, sample_rate
            return None, sample_rate
            
        except Exception as e:
            self.add_log(f"❌ Recording error: {e}")
            return None, sample_rate
        finally:
            is_recording = False

    def listen_with_sounddevice(self):
        try:
            self.set_listening(True)
            
            audio_data, sample_rate = self.record_audio_direct(duration=5)
            
            if audio_data is None:
                return ""
            
            audio_data = (audio_data * 32767).astype(np.int16)
            audio_source = sr.AudioData(audio_data.tobytes(), sample_rate, 2)
            
            cmd = recognizer.recognize_google(audio_source).lower()
            wake = f"hi {self.assistant_name.lower()}"
            if wake in cmd:
                cmd = cmd.replace(wake, "").strip()
                self.add_log(f"You: {cmd}")
                
                # Store for conversation logging
                self.last_user_command = cmd
                
                # Log user speech to memory
                ingestor.log_app_activity("voice_command", cmd)
                
                return cmd
                
        except sr.UnknownValueError:
            self.add_log("❌ Didn't understand audio")
        except sr.RequestError as e:
            self.add_log(f"🌐 Speech service error: {e}")
        except Exception as e:
            self.add_log(f"⚠️ Voice recognition error: {e}")
        finally:
            self.set_listening(False)
        return ""

    def listen_with_fallback(self):
        result = self.listen_with_sounddevice()
        if result:
            return result
            
        try:
            self.set_listening(True)
            with sr.Microphone() as source:
                self.add_log("🎤 Using fallback microphone...")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                cmd = recognizer.recognize_google(audio).lower()
                wake = f"hi {self.assistant_name.lower()}"
                if wake in cmd:
                    cmd = cmd.replace(wake, "").strip()
                    self.add_log(f"You: {cmd}")
                    
                    # Store for conversation logging
                    self.last_user_command = cmd
                    
                    # Log user speech to memory
                    ingestor.log_app_activity("voice_command", cmd)
                    
                    return cmd
        except sr.WaitTimeoutError:
            pass
        except sr.UnknownValueError:
            self.add_log("❌ Didn't understand")
        except sr.RequestError:
            self.add_log("🌐 No internet connection")
        except Exception as e:
            self.add_log(f"⚠️ Fallback error: {e}")
        finally:
            self.set_listening(False)
        return ""

    def listen(self):
        return self.listen_with_fallback()

    def get_contextual_response(self, command):
        """Use memory to provide contextual responses"""
        if not MEMORIA_AVAILABLE:
            return None
            
        try:
            # Search for relevant memories
            searcher = SemanticSearcher(memory_vault)
            relevant_memories = searcher.query(command, limit=3)
            
            if relevant_memories:
                context = "I remember you mentioned something similar before. "
                for mem in relevant_memories[:2]:
                    # Extract just the main content
                    content = mem['content']
                    if ":" in content:
                        content = content.split(":", 1)[1].strip()
                    context += content + ". "
                return context
        except Exception as e:
            print(f"Context search error: {e}")
        
        return None

    def process(self, cmd):
        if not cmd: 
            return
            
        cmd_lower = cmd.lower()
        self.add_log(f"Processing: {cmd}")

        # Try to get contextual response from memory
        context = self.get_contextual_response(cmd)
        if context:
            self.speak(context)
            return

        # Weather command
        if "weather" in cmd_lower:
            if "in" in cmd_lower:
                city = cmd_lower.split("in")[-1].strip()
            else:
                city = self.location
            weather = self.get_weather(city)
            self.speak(weather)
            return

        # Time command
        if "time" in cmd_lower:
            current_time = datetime.datetime.now().strftime("%I:%M %p")
            self.speak(f"The current time is {current_time}")
            return

        # Date command
        if "date" in cmd_lower or "today" in cmd_lower:
            current_date = datetime.datetime.now().strftime("%A, %B %d, %Y")
            self.speak(f"Today is {current_date}")
            return

        # Memory query commands
        if any(word in cmd_lower for word in ["remember", "recall", "what did", "when did"]):
            if not MEMORIA_AVAILABLE:
                self.speak("Memory features require the memoria-tool package. Please install it.")
                return
                
            try:
                # Search memories for relevant information
                searcher = SemanticSearcher(memory_vault)
                results = searcher.query(cmd_lower, limit=3)
                if results:
                    response = "I remember: "
                    for i, mem in enumerate(results):
                        response += f"{i+1}. {mem['content']}. "
                    self.speak(response)
                else:
                    self.speak("I don't have any memories about that yet.")
            except Exception as e:
                self.speak("There was an error accessing memories.")
            return

        # IoT Device Control
        device_controlled = False
        for device_name in devices:
            if device_name.lower() in cmd_lower:
                if "on" in cmd_lower or "turn on" in cmd_lower:
                    mqtt_client.publish(MQTT_TOPIC, f"{device_name.upper()}_ON")
                    devices[device_name] = "ON"
                    
                    # Log to memory
                    ingestor.log_app_activity("device_control", f"Turned on {device_name} via voice: {cmd}")
                    
                    self.speak(f"Turning on {device_name}")
                    device_controlled = True
                elif "off" in cmd_lower or "turn off" in cmd_lower:
                    mqtt_client.publish(MQTT_TOPIC, f"{device_name.upper()}_OFF")
                    devices[device_name] = "OFF"
                    
                    # Log to memory
                    ingestor.log_app_activity("device_control", f"Turned off {device_name} via voice: {cmd}")
                    
                    self.speak(f"Turning off {device_name}")
                    device_controlled = True
                
                if device_controlled:
                    save_devices()
                    self.refresh_devices()
                    return

        # YouTube Music
        if "play" in cmd_lower:
            song = cmd_lower.replace("play", "").strip()
            if song:
                self.speak(f"Playing {song} on YouTube")
                self.add_log(f"🎵 Playing on YouTube: {song}")
                
                # Log to memory
                ingestor.log_app_activity("media_playback", f"Played: {song}")
                
                try:
                    threading.Thread(
                        target=pywhatkit.playonyt, 
                        args=(song,), 
                        daemon=True
                    ).start()
                except Exception as e:
                    self.speak(f"Failed to play {song}")
                    self.add_log(f"YouTube error: {e}")
            return

        # Wikipedia Search
        if any(keyword in cmd_lower for keyword in ["search", "who is", "what is", "tell me about"]):
            query = cmd_lower
            for keyword in ["search", "who is", "what is", "tell me about"]:
                query = query.replace(keyword, "").strip()
            
            if query:
                self.speak(f"Searching for {query}")
                try:
                    result = wikipedia.summary(query, sentences=2)
                    
                    # Log search to memory
                    ingestor.log_app_activity("knowledge_search", f"Searched: {query}")
                    
                    self.speak(result)
                except wikipedia.exceptions.DisambiguationError as e:
                    self.speak(f"Multiple results found. Please be more specific: {e.options[0]}")
                except wikipedia.exceptions.PageError:
                    self.speak("Sorry, no information found on Wikipedia")
                except Exception as e:
                    self.speak("Wikipedia search failed")
            return

        # Jokes
        if "joke" in cmd_lower:
            try:
                joke = pyjokes.get_joke()
                self.speak(joke)
            except:
                self.speak("Why don't scientists trust atoms? Because they make up everything!")
            return

        # Greetings
        if any(word in cmd_lower for word in ["hello", "hi", "hey"]):
            greetings = [
                f"Hello! How can I help you today?",
                f"Hi there! What can I do for you?",
                f"Hey! Ready to assist you!"
            ]
            self.speak(np.random.choice(greetings))
            return

        # Exit command
        if any(word in cmd_lower for word in ["exit", "quit", "goodbye", "bye", "stop"]):
            self.speak("Goodbye! Have a great day!")
            self.root.after(1000, self.root.quit)
            return

        # Default response
        self.speak("I can help with weather, time, device control, YouTube music, jokes, or Wikipedia searches. Try saying 'play music' or 'what's the weather'?")

    def voice_loop(self):
        """Main voice recognition loop"""
        while True:
            try:
                cmd = self.listen()
                if cmd:
                    self.process(cmd)
                time.sleep(1)
            except Exception as e:
                self.add_log(f"Voice loop error: {e}")
                time.sleep(2)

# ================= MAIN =================
app = None

def main():
    global app
    try:
        app = HiJammePro()
        app.root.mainloop()
    except Exception as e:
        print(f"Application error: {e}")
        messagebox.showerror("Error", f"Failed to start application: {e}")

if __name__ == "__main__":
    main()