# utils/constants.py
"""
Constants for Hi Jamme Pro with Dynamic Response Templates
"""

# Application Information
APP_NAME = "Hi Jamme 2.0 Pro"
APP_VERSION = "2.0.0"
APP_DESCRIPTION = "Advanced AI Voice Assistant with Memory"

# File Paths
DATA_DIR = "data"
CONFIG_DIR = "data/config"
MEMORIES_DIR = "data/memories"
MODELS_DIR = "data/models"
LOGS_DIR = "data/logs"
BACKUPS_DIR = "data/backups"

# Memory System
MEMORY_TYPES = {
    "conversation": "User-assistant conversations",
    "command": "Voice commands",
    "file_system": "File system events",
    "browser_history": "Web browsing history",
    "app_activity": "Application activities",
    "system_event": "System events",
    "user_preference": "User preferences",
    "reminder": "Scheduled reminders",
    "note": "User notes",
    "task": "Todo tasks",
    "ocr_result": "Text from images",
    "automation": "Automation rules"
}

# Voice Settings
DEFAULT_VOICE_RATE = 165
DEFAULT_VOICE_VOLUME = 0.8
VOICE_TIMEOUT = 5  # seconds
VOICE_PHRASE_LIMIT = 10  # seconds

# MQTT Settings
MQTT_BROKER = "d96ec815816545f597d2543c6eabb655.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_TOPIC = "hijamme/device"
MQTT_USERNAME = "GJS0001@proton.me"
MQTT_PASSWORD = "User.0001@"

# API Keys (These should be set in config files)
WEATHER_API_KEY = "8222a68f458999eb80c08123cc7ea547"
NEWS_API_KEY = "34d8447837654461af4a07b4218eed05"  # Set in config

# Feature Flags
FEATURE_FLAGS = {
    "auto_ingestion": True,
    "smart_home": True,
    "computer_vision": True,
    "web_integration": True,
    "learning_engine": True,
    "automation": True,
    "calendar_sync": True,
    "email_integration": True
}

# UI Constants
THEMES = {
    "dark": {
        "bg_primary": "#000000",
        "bg_secondary": "#0a0a0a", 
        "accent_primary": "#00ff88",
        "accent_secondary": "#00aaff",
        "text_primary": "#ffffff",
        "text_secondary": "#cccccc",
        "error": "#ff3366",
        "success": "#00ff88",
        "warning": "#ffaa00"
    },
    "light": {
        "bg_primary": "#ffffff",
        "bg_secondary": "#f0f0f0",
        "accent_primary": "#0077cc",
        "accent_secondary": "#0099ff", 
        "text_primary": "#000000",
        "text_secondary": "#333333",
        "error": "#cc0000",
        "success": "#007700",
        "warning": "#cc7700"
    }
}

# Animation Settings
ANIMATION_FPS = 60
VOICE_VISUALIZATION_RADIUS = 75
PULSE_AMPLITUDE = 50
WAVE_SPEED = 0.18

# Smart Home Devices
DEFAULT_DEVICES = {
    "Light": "OFF",
    "Fan": "OFF",
    "TV": "OFF",
    "AC": "OFF"
}

# Command Categories
COMMAND_CATEGORIES = {
    "weather": ["weather", "temperature", "forecast", "humidity"],
    "music": ["play", "music", "song", "youtube", "spotify"],
    "smart_home": ["turn on", "turn off", "light", "fan", "tv", "ac", "device"],
    "reminder": ["remind", "reminder", "alert", "notify"],
    "calendar": ["meeting", "appointment", "schedule", "event", "calendar"],
    "information": ["what is", "who is", "search", "wikipedia", "look up"],
    "productivity": ["note", "task", "todo", "list", "remember"],
    "communication": ["email", "message", "send", "text", "contact"],
    "automation": ["automation", "routine", "when i say", "automatically"],
    "learning": ["learn", "pattern", "habit", "suggest", "prediction"],
    "web": ["browse", "news", "headlines", "latest", "trending"],
    "vision": ["image", "picture", "photo", "text in", "face", "detect"]
}

# File Type Categories
FILE_CATEGORIES = {
    "documents": [".txt", ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx"],
    "images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"],
    "audio": [".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg"],
    "video": [".mp4", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".php"]
}

# Privacy Settings
PRIVACY_LEVELS = {
    "minimal": ["conversation", "command"],
    "balanced": ["conversation", "command", "file_system", "app_activity"],
    "comprehensive": ["conversation", "command", "file_system", "browser_history", "app_activity", "system_event"]
}

# Response Template Generator
def get_response_templates(assistant_name="Jamme"):
    """Get response templates with dynamic assistant name"""
    return {
        "greeting": [
            f"Hello! I'm {assistant_name}, how can I help you today?",
            f"Hi there! {assistant_name} here, what can I do for you?",
            f"Hey! {assistant_name} ready to assist!",
            f"Greetings! I'm {assistant_name}, your personal assistant.",
            f"Welcome! I'm {assistant_name}, at your service!",
            f"Hi! {assistant_name} reporting for duty!",
            f"Hello there! I'm {assistant_name}, your digital companion."
        ],
        "wake_response": [
            f"Yes? {assistant_name} here, listening...",
            f"I'm listening, {assistant_name} at your service!",
            f"Hello! {assistant_name} is ready for your command.",
            f"Hi there! What can {assistant_name} help you with?",
            f"Ready when you are, {assistant_name} standing by!",
            f"At your command! {assistant_name} is all ears."
        ],
        "unknown_command": [
            f"I'm not sure how to help with that. Try asking {assistant_name} about weather, reminders, or smart home control.",
            f"I don't understand that command yet. {assistant_name} can help with music, information, or device control.",
            f"Could you rephrase that? {assistant_name} is good with weather, calendar, and automation tasks.",
            f"I'm still learning that one. {assistant_name} can assist with many other things though!",
            f"That's beyond my current abilities. {assistant_name} excels at practical tasks and information."
        ],
        "error": [
            f"I encountered an error. Please try again.",
            f"Something went wrong. Let {assistant_name} try that again.",
            f"I'm having trouble with that right now. Please check your connection and try again.",
            f"Technical difficulty detected. {assistant_name} will retry.",
            f"Operation failed. {assistant_name} suggests trying again in a moment."
        ],
        "success": [
            f"Done!",
            f"Completed successfully!",
            f"All set!",
            f"Operation completed!",
            f"Task accomplished!",
            f"Mission complete!"
        ],
        "learning_suggestions": [
            f"Based on your patterns, {assistant_name} suggests: ",
            f"Thinking about your usual routine, {assistant_name} recommends: ",
            f"Since you often do this, {assistant_name} thinks you might want to: ",
            f"Learning from your habits, {assistant_name} believes you'd like to: "
        ],
        "weather_response": [
            f"Here's the weather update from {assistant_name}: ",
            f"{assistant_name} has your weather report: ",
            f"According to the latest data, {assistant_name} reports: ",
            f"Weather briefing from {assistant_name}: "
        ],
        "music_response": [
            f"{assistant_name} is playing your music now!",
            f"Music time! {assistant_name} is on it.",
            f"Let's get the tunes going! {assistant_name} is setting up your music.",
            f"Your music is starting now, courtesy of {assistant_name}!"
        ],
        "device_control": [
            f"{assistant_name} has controlled your device.",
            f"Device operation complete! {assistant_name} handled it.",
            f"Your smart home device has been updated by {assistant_name}.",
            f"{assistant_name} successfully executed your device command."
        ],
        "search_response": [
            f"{assistant_name} found this information: ",
            f"According to my research, {assistant_name} can tell you: ",
            f"Here's what {assistant_name} discovered: ",
            f"Based on available information, {assistant_name} reports: "
        ],
        "joke_response": [
            f"Here's a joke from {assistant_name}: ",
            f"{assistant_name} thought you might enjoy this: ",
            f"Time for some humor from {assistant_name}: ",
            f"Let me brighten your day, says {assistant_name}: "
        ],
        "time_response": [
            f"{assistant_name} reports the current time is: ",
            f"According to my clock, it's: ",
            f"The time is: ",
            f"{assistant_name} confirms it's currently: "
        ],
        "help_response": [
            f"{assistant_name} can help you with: weather, music, smart home control, reminders, information search, jokes, and much more!",
            f"I'm {assistant_name}, your multi-talented assistant! I can handle weather, music, device control, searches, reminders, and entertainment.",
            f"Here's what {assistant_name} can do: control smart devices, play music, provide weather updates, search information, tell jokes, set reminders, and assist with productivity tasks.",
            f"As {assistant_name}, I'm equipped to help with: home automation, entertainment, information, scheduling, and daily assistance tasks."
        ],
        "goodbye": [
            f"Goodbye! {assistant_name} will be here when you need me.",
            f"See you later! {assistant_name} is always ready to help.",
            f"Farewell! Don't hesitate to call on {assistant_name} anytime.",
            f"Until next time! {assistant_name} is just a call away.",
            f"Take care! {assistant_name} will be waiting for your return."
        ]
    }

# Default response templates (for backward compatibility)
RESPONSE_TEMPLATES = get_response_templates()

# Assistant Capabilities Description
def get_capabilities_description(assistant_name="Jamme"):
    """Get dynamic capabilities description"""
    return f"""
{assistant_name} is your advanced AI assistant with these capabilities:

🤖 **Core Features**
• Voice-controlled smart home device management
• Real-time weather information and forecasts  
• Music and video playback via YouTube
• Wikipedia and web search integration
• Joke telling and entertainment
• Time, date, and scheduling assistance

🧠 **Intelligent Features**
• Personalized learning from your routines
• Predictive suggestions based on patterns
• Memory system that recalls past interactions
• Context-aware responses and conversations
• Automated data ingestion from your digital life

🏠 **Smart Home Control**
• Voice control of lights, fans, and appliances
• MQTT-based device integration
• Real-time device status monitoring
• Group device management

📊 **Productivity Tools**
• Reminder and alert system
• Note-taking and task management
• Calendar integration and scheduling
• File system monitoring and organization

🔒 **Privacy & Security**
• Local encrypted memory storage
• User-controlled data ingestion
• Secure voice processing
• Transparent privacy settings

{assistant_name} is constantly evolving and learning to serve you better!
"""

# Contextual Response Helper Functions
def get_contextual_greeting(assistant_name, context=None):
    """Get contextual greeting based on situation"""
    templates = get_response_templates(assistant_name)
    
    if context == "morning":
        return f"Good morning! {assistant_name} here, ready to start your day!"
    elif context == "afternoon":
        return f"Good afternoon! {assistant_name} reporting for duty!"
    elif context == "evening":
        return f"Good evening! {assistant_name} here to help you unwind."
    elif context == "night":
        return f"Still awake? {assistant_name} is here for your late-night needs!"
    elif context == "returning":
        return f"Welcome back! {assistant_name} missed you!"
    elif context == "first_time":
        return f"Welcome! I'm {assistant_name}, your new AI companion. Let's get started!"
    else:
        import random
        return random.choice(templates["greeting"])

def get_random_response(assistant_name, response_type):
    """Get random response of specified type"""
    templates = get_response_templates(assistant_name)
    if response_type in templates:
        import random
        return random.choice(templates[response_type])
    return ""

# Feature-specific response generators
def get_learning_response(assistant_name, confidence_level):
    """Get learning-related response based on confidence"""
    if confidence_level > 0.7:
        return f"{assistant_name} has high confidence in this suggestion based on your patterns!"
    elif confidence_level > 0.4:
        return f"{assistant_name} is moderately confident about this based on your habits."
    else:
        return f"{assistant_name} is still learning your patterns, but here's a suggestion."

def get_error_response(assistant_name, error_type="general"):
    """Get error response based on error type"""
    templates = get_response_templates(assistant_name)
    import random
    base_response = random.choice(templates["error"])
    
    if error_type == "network":
        return f"{base_response} Network connectivity issue detected."
    elif error_type == "device":
        return f"{base_response} Smart device communication failed."
    elif error_type == "api":
        return f"{base_response} External service unavailable."
    elif error_type == "memory":
        return f"{base_response} Memory system access error."
    else:
        return base_response