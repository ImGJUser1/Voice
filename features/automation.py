# features/automation.py
import json
import threading
from datetime import datetime, time
import re

class AutomationEngine:
    """Smart automation rules engine"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        self.automations = []
        self.triggers = {}
        
    def initialize(self):
        """Initialize automation engine"""
        self.load_automations()
        self.start_automation_monitor()
        
    def load_automations(self):
        """Load automation rules"""
        try:
            with open('data/config/automations.json', 'r') as f:
                self.automations = json.load(f)
        except FileNotFoundError:
            self.automations = [
                {
                    'id': 1,
                    'name': 'Good Morning',
                    'trigger': 'voice:good morning',
                    'actions': [
                        {'type': 'speak', 'message': 'Good morning! Have a great day!'},
                        {'type': 'weather', 'location': 'current'}
                    ],
                    'enabled': True
                },
                {
                    'id': 2,
                    'name': 'Good Night',
                    'trigger': 'voice:good night',
                    'actions': [
                        {'type': 'speak', 'message': 'Good night! Sleep well!'},
                        {'type': 'smart_home', 'device': 'all lights', 'action': 'off'}
                    ],
                    'enabled': True
                }
            ]
            
    def save_automations(self):
        """Save automation rules"""
        with open('data/config/automations.json', 'w') as f:
            json.dump(self.automations, f, indent=2)
            
    def create_automation(self, name, trigger, actions):
        """Create new automation rule"""
        automation = {
            'id': len(self.automations) + 1,
            'name': name,
            'trigger': trigger,
            'actions': actions,
            'enabled': True,
            'created': datetime.now().isoformat()
        }
        
        self.automations.append(automation)
        self.save_automations()
        return automation
        
    def evaluate_triggers(self, context):
        """Evaluate all triggers against current context"""
        for automation in self.automations:
            if not automation['enabled']:
                continue
                
            if self.check_trigger(automation['trigger'], context):
                self.execute_automation(automation)
                
    def check_trigger(self, trigger, context):
        """Check if trigger condition is met"""
        if trigger.startswith('voice:'):
            voice_trigger = trigger.replace('voice:', '')
            return voice_trigger in context.get('command', '')
            
        elif trigger.startswith('time:'):
            time_trigger = trigger.replace('time:', '')
            current_time = datetime.now().strftime('%H:%M')
            return current_time == time_trigger
            
        elif trigger.startswith('schedule:'):
            # "schedule:weekday:08:00"
            parts = trigger.split(':')
            if len(parts) == 3:
                days, time_str = parts[1], parts[2]
                current_day = datetime.now().strftime('%A').lower()
                current_time = datetime.now().strftime('%H:%M')
                
                if days == 'weekday' and current_day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']:
                    return current_time == time_str
                elif days == 'weekend' and current_day in ['saturday', 'sunday']:
                    return current_time == time_str
                elif current_day == days:
                    return current_time == time_str
                    
        return False
        
    def execute_automation(self, automation):
        """Execute automation actions"""
        print(f"Executing automation: {automation['name']}")
        
        for action in automation['actions']:
            try:
                self.execute_action(action)
            except Exception as e:
                print(f"Action execution error: {e}")
                
    def execute_action(self, action):
        """Execute a single action"""
        action_type = action['type']
        
        if action_type == 'speak':
            self.assistant.voice.speak(action['message'])
            
        elif action_type == 'smart_home':
            device = action.get('device', '')
            device_action = action.get('action', '')
            # Execute via smart home module
            if hasattr(self.assistant.features['smart_home'], 'control_device'):
                self.assistant.features['smart_home'].control_device(device, device_action)
                
        elif action_type == 'weather':
            location = action.get('location', 'current')
            # Get weather via web integration
            if hasattr(self.assistant.features['web'], 'get_weather'):
                weather = self.assistant.features['web'].get_weather(location)
                self.assistant.voice.speak(weather)
                
        elif action_type == 'reminder':
            # Create reminder via productivity module
            if hasattr(self.assistant.features['productivity'], 'add_reminder'):
                self.assistant.features['productivity'].add_reminder(
                    action.get('message', 'Automated reminder'),
                    action.get('time', 'now')
                )
                
    def start_automation_monitor(self):
        """Start background automation monitoring"""
        def monitor_automations():
            while self.assistant.is_running:
                try:
                    context = {
                        'time': datetime.now().strftime('%H:%M'),
                        'day': datetime.now().strftime('%A').lower()
                    }
                    self.evaluate_triggers(context)
                    threading.Event().wait(30)  # Check every 30 seconds
                except Exception as e:
                    print(f"Automation monitor error: {e}")
                    
        thread = threading.Thread(target=monitor_automations, daemon=True)
        thread.start()
        
    def can_handle(self, command):
        """Check if this module can handle the command"""
        automation_keywords = [
            'automation', 'routine', 'when i say', 'automatically',
            'create rule', 'set up', 'trigger'
        ]
        return any(keyword in command for keyword in automation_keywords)
        
    def handle_command(self, command):
        """Handle automation-related commands"""
        if 'create automation' in command or 'set up routine' in command:
            return self.handle_create_automation(command)
            
        elif 'list automations' in command or 'show routines' in command:
            return self.handle_list_automations(command)
            
        elif 'when i say' in command:
            return self.handle_voice_trigger_automation(command)
            
        return None
        
    def handle_create_automation(self, command):
        """Handle creating new automations via voice"""
        # Simple voice parsing for common automations
        if 'good morning' in command:
            automation = self.create_automation(
                name="Good Morning Routine",
                trigger="voice:good morning",
                actions=[
                    {'type': 'speak', 'message': 'Good morning! Here is your daily briefing.'},
                    {'type': 'weather', 'location': 'current'},
                    {'type': 'calendar', 'action': 'read_today'}
                ]
            )
            return "Created your Good Morning routine! Say 'good morning' to activate it."
            
        elif 'good night' in command:
            automation = self.create_automation(
                name="Good Night Routine",
                trigger="voice:good night",
                actions=[
                    {'type': 'speak', 'message': 'Good night! Turning off lights and setting alarms.'},
                    {'type': 'smart_home', 'device': 'all lights', 'action': 'off'},
                    {'type': 'reminder', 'message': 'Take medication', 'time': '08:00'}
                ]
            )
            return "Created your Good Night routine! Say 'good night' to activate it."
            
        return "I can help create automations for 'good morning' or 'good night' routines."
        
    def handle_list_automations(self, command):
        """List all active automations"""
        if not self.automations:
            return "You don't have any automations set up yet."
            
        response = "Your active automations:\n"
        for automation in self.automations:
            if automation['enabled']:
                response += f"- {automation['name']} (trigger: {automation['trigger']})\n"
                
        return response
        
    def handle_voice_trigger_automation(self, command):
        """Create automation with voice trigger"""
        # "When I say I'm home, turn on the lights"
        match = re.search(r"when i say (.+?), (.+)", command)
        if match:
            trigger_phrase = match.group(1).strip()
            action_description = match.group(2).strip()
            
            automation = self.create_automation(
                name=f"Voice: {trigger_phrase}",
                trigger=f"voice:{trigger_phrase}",
                actions=[
                    {'type': 'speak', 'message': f'Executing: {action_description}'}
                ]
            )
            return f"Created automation! When you say '{trigger_phrase}', I'll {action_description}"
            
        return "Please specify what you want me to do. Example: 'When I say I'm home, turn on the lights'"
        
    def shutdown(self):
        """Cleanup on shutdown"""
        self.save_automations()