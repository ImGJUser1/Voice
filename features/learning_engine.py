# features/learning_engine.py
import json
import time
from datetime import datetime, timedelta
import threading

class LearningEngine:
    """Personalized learning and predictive suggestions with dynamic name integration"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        self.user_patterns = {}
        self.habit_data = {}
        self.prediction_model = None
        
    def initialize(self):
        """Initialize learning engine"""
        self.load_user_patterns()
        self.start_analysis_thread()
        
    def load_user_patterns(self):
        """Load learned user patterns"""
        try:
            with open('data/config/user_patterns.json', 'r') as f:
                self.user_patterns = json.load(f)
        except FileNotFoundError:
            self.user_patterns = {
                'command_frequency': {},
                'time_patterns': {},
                'preference_scores': {},
                'habit_chains': {},
                'assistant_name': self.assistant.assistant_name  # Store current assistant name
            }
            
    def save_user_patterns(self):
        """Save learned patterns"""
        # Update assistant name in patterns
        self.user_patterns['assistant_name'] = self.assistant.assistant_name
        with open('data/config/user_patterns.json', 'w') as f:
            json.dump(self.user_patterns, f, indent=2)
            
    def start_analysis_thread(self):
        """Start background pattern analysis"""
        def analyze_patterns():
            while getattr(self.assistant, 'is_running', True):
                try:
                    self.analyze_recent_behavior()
                    self.update_predictions()
                    time.sleep(300)  # Analyze every 5 minutes
                except Exception as e:
                    print(f"Pattern analysis error: {e}")
                    time.sleep(60)
                    
        thread = threading.Thread(target=analyze_patterns, daemon=True)
        thread.start()
        
    def analyze_recent_behavior(self):
        """Analyze recent user behavior for patterns"""
        # Check if memory system is available
        if not hasattr(self.assistant, 'memory') or not hasattr(self.assistant.memory, 'get_recent_commands'):
            return
            
        recent_commands = self.assistant.memory.get_recent_commands(50)
        
        # Analyze time-based patterns
        current_hour = datetime.now().hour
        for command in recent_commands:
            cmd_type = self.categorize_command(command['content'])
            hour = command['timestamp'].hour if hasattr(command['timestamp'], 'hour') else datetime.fromisoformat(command['timestamp']).hour
            
            if hour not in self.user_patterns['time_patterns']:
                self.user_patterns['time_patterns'][hour] = {}
                
            if cmd_type not in self.user_patterns['time_patterns'][hour]:
                self.user_patterns['time_patterns'][hour][cmd_type] = 0
                
            self.user_patterns['time_patterns'][hour][cmd_type] += 1
            
        # Update command frequency
        for command in recent_commands:
            cmd = command['content'].lower()
            if cmd not in self.user_patterns['command_frequency']:
                self.user_patterns['command_frequency'][cmd] = 0
            self.user_patterns['command_frequency'][cmd] += 1
            
        self.save_user_patterns()
        
    def categorize_command(self, command):
        """Categorize commands into types"""
        command_lower = command.lower()
        
        categories = {
            'weather': ['weather', 'temperature', 'forecast', 'humidity'],
            'music': ['play', 'music', 'song', 'youtube', 'spotify'],
            'smart_home': ['turn on', 'turn off', 'light', 'fan', 'device'],
            'reminder': ['remind', 'reminder', 'alert', 'remember'],
            'calendar': ['meeting', 'appointment', 'schedule', 'calendar'],
            'information': ['what is', 'who is', 'search', 'wikipedia', 'tell me about'],
            'productivity': ['note', 'task', 'todo', 'list', 'joke', 'time', 'date'],
            'assistant': [f"hi {self.assistant.assistant_name.lower()}", 'hello', 'hey', 'good morning', 'good evening']
        }
        
        for category, keywords in categories.items():
            if any(keyword in command_lower for keyword in keywords):
                return category
                
        return 'other'
        
    def update_predictions(self):
        """Update predictive suggestions based on patterns"""
        current_hour = datetime.now().hour
        current_weekday = datetime.now().strftime('%A')
        
        # Get likely actions for current time
        time_patterns = self.user_patterns['time_patterns'].get(current_hour, {})
        if time_patterns:
            most_likely = max(time_patterns.items(), key=lambda x: x[1])
            total_commands = sum(time_patterns.values())
            confidence = most_likely[1] / total_commands if total_commands > 0 else 0
            
            self.user_patterns['current_prediction'] = {
                'action_type': most_likely[0],
                'confidence': confidence,
                'trigger': f"time_{current_hour}",
                'total_patterns': len(time_patterns)
            }
            
    def get_predictive_suggestion(self):
        """Get predictive suggestion for current context with personalized name"""
        prediction = self.user_patterns.get('current_prediction')
        if not prediction or prediction['confidence'] < 0.3:
            return None
        
        assistant_name = self.assistant.assistant_name
        
        suggestions = {
            'weather': f"Hey {assistant_name}, would you like to know today's weather?",
            'music': f"{assistant_name}, would you like me to play some music?",
            'smart_home': f"{assistant_name}, should I adjust your smart home devices?",
            'reminder': f"{assistant_name}, do you need to set any reminders for today?",
            'calendar': f"{assistant_name}, would you like to check your calendar?",
            'information': f"{assistant_name}, is there anything you'd like me to look up?",
            'productivity': f"{assistant_name}, would you like to review your tasks for today?",
            'assistant': f"Hello! I'm here and ready to help you with anything you need."
        }
        
        return suggestions.get(prediction['action_type'])
        
    def get_contextual_welcome(self):
        """Get contextual welcome message based on time and patterns"""
        current_hour = datetime.now().hour
        assistant_name = self.assistant.assistant_name
        
        # Time-based greetings
        if 5 <= current_hour < 12:
            time_greeting = "Good morning"
        elif 12 <= current_hour < 17:
            time_greeting = "Good afternoon"
        elif 17 <= current_hour < 21:
            time_greeting = "Good evening"
        else:
            time_greeting = "Hello"
            
        # Get prediction for contextual suggestion
        prediction = self.user_patterns.get('current_prediction')
        contextual_part = ""
        
        if prediction and prediction['confidence'] > 0.4:
            contextual_suggestions = {
                'weather': "Would you like a weather update?",
                'music': "Shall I play some music for you?",
                'smart_home': "Need help with your smart devices?",
                'reminder': "Any reminders to set for today?",
                'calendar': "Shall we check your schedule?",
                'information': "Anything you'd like me to research?",
                'productivity': "Ready to tackle your tasks?"
            }
            contextual_part = f" {contextual_suggestions.get(prediction['action_type'], 'How can I assist you today?')}"
        
        return f"{time_greeting}! I'm {assistant_name}.{contextual_part}"
        
    def can_handle(self, command):
        """Check if this module can handle the command"""
        learning_keywords = [
            'learn', 'pattern', 'habit', 'suggest', 'prediction',
            'usually', 'typical', 'routine', 'my patterns',
            'what do i usually', 'my habits'
        ]
        command_lower = command.lower()
        return any(keyword in command_lower for keyword in learning_keywords)
        
    def handle_command(self, command):
        """Handle learning-related commands with personalized responses"""
        command_lower = command.lower()
        assistant_name = self.assistant.assistant_name
        
        if 'suggest' in command_lower or 'what should' in command_lower:
            suggestion = self.get_predictive_suggestion()
            if suggestion:
                return suggestion
            else:
                return f"{assistant_name}: I'm still learning your patterns. Keep using me regularly and I'll get better at suggesting what you need!"
            
        elif 'learn' in command_lower:
            patterns_count = len(self.user_patterns.get('time_patterns', {}))
            if patterns_count > 10:
                return f"{assistant_name}: I've learned {patterns_count} patterns from our interactions! I'm getting to know your routine better every day."
            else:
                return f"{assistant_name}: I'm constantly learning from your commands to provide better suggestions! The more we talk, the smarter I get."
            
        elif 'pattern' in command_lower or 'habit' in command_lower or 'routine' in command_lower:
            return self.describe_user_patterns()
            
        elif 'how smart' in command_lower or 'how much do you know' in command_lower:
            return self.describe_learning_progress()
            
        elif 'reset learning' in command_lower or 'forget everything' in command_lower:
            return self.reset_learning_data()
            
        return None
        
    def describe_user_patterns(self):
        """Describe learned user patterns with personalized messaging"""
        if not self.user_patterns.get('time_patterns'):
            return f"{self.assistant.assistant_name}: I haven't learned enough patterns yet. Keep using me regularly and I'll start recognizing your routines!"
            
        # Find most common activity times
        common_activities = {}
        for hour, activities in self.user_patterns['time_patterns'].items():
            for activity, count in activities.items():
                if activity not in common_activities:
                    common_activities[activity] = []
                common_activities[activity].append((hour, count))
                
        description = f"{self.assistant.assistant_name}: Here's what I've learned about your routine:\n"
        for activity, times in list(common_activities.items())[:4]:  # Show top 4
            times.sort(key=lambda x: x[1], reverse=True)
            peak_hour = times[0][0]
            activity_display = self.format_activity_name(activity)
            description += f"• You often {activity_display} around {peak_hour}:00\n"
            
        description += "\nI use these patterns to anticipate your needs and provide better suggestions!"
        return description
        
    def format_activity_name(self, activity):
        """Format activity names for natural language"""
        activity_names = {
            'weather': 'check the weather',
            'music': 'listen to music',
            'smart_home': 'control smart devices',
            'reminder': 'set reminders',
            'calendar': 'check your calendar',
            'information': 'search for information',
            'productivity': 'manage tasks',
            'assistant': 'interact with me'
        }
        return activity_names.get(activity, activity)
        
    def describe_learning_progress(self):
        """Describe how much the assistant has learned"""
        total_patterns = len(self.user_patterns.get('time_patterns', {}))
        total_commands = sum(self.user_patterns.get('command_frequency', {}).values())
        unique_commands = len(self.user_patterns.get('command_frequency', {}))
        
        progress_messages = [
            f"{self.assistant.assistant_name}: I've learned {total_patterns} time-based patterns from our {total_commands} interactions!",
            f"{self.assistant.assistant_name}: I recognize {unique_commands} different commands you frequently use.",
            f"{self.assistant.assistant_name}: I'm getting smarter every day! I can now predict some of your needs based on your routines."
        ]
        
        if total_patterns > 20:
            progress_messages.append(f"{self.assistant.assistant_name}: I have a good understanding of your daily habits and can provide helpful suggestions!")
        elif total_patterns > 10:
            progress_messages.append(f"{self.assistant.assistant_name}: I'm starting to recognize your patterns and will soon be able to anticipate your needs!")
        else:
            progress_messages.append(f"{self.assistant.assistant_name}: Keep interacting with me so I can learn more about your preferences!")
            
        return " ".join(progress_messages[:2])  # Return first two messages
        
    def reset_learning_data(self):
        """Reset all learned data"""
        self.user_patterns = {
            'command_frequency': {},
            'time_patterns': {},
            'preference_scores': {},
            'habit_chains': {},
            'assistant_name': self.assistant.assistant_name
        }
        self.save_user_patterns()
        return f"{self.assistant.assistant_name}: I've reset all my learning data. I'll start fresh and learn your new patterns as we continue our conversations!"
        
    def get_learning_stats(self):
        """Get learning statistics for display in GUI"""
        return {
            'total_patterns': len(self.user_patterns.get('time_patterns', {})),
            'total_commands': sum(self.user_patterns.get('command_frequency', {}).values()),
            'unique_commands': len(self.user_patterns.get('command_frequency', {})),
            'prediction_confidence': self.user_patterns.get('current_prediction', {}).get('confidence', 0),
            'assistant_name': self.assistant.assistant_name
        }
        
    def shutdown(self):
        """Cleanup on shutdown"""
        self.save_user_patterns()