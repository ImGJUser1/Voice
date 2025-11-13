# features/productivity.py
import json
from datetime import datetime, timedelta
import threading

class ProductivityManager:
    """Notes, tasks, reminders, and time tracking"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        self.notes = []
        self.tasks = []
        self.reminders = []
        self.time_tracking = {}
        
    def initialize(self):
        """Initialize productivity manager"""
        self.load_data()
        self.start_reminder_checker()
        
    def load_data(self):
        """Load productivity data"""
        try:
            with open('data/config/productivity.json', 'r') as f:
                data = json.load(f)
                self.notes = data.get('notes', [])
                self.tasks = data.get('tasks', [])
                self.reminders = data.get('reminders', [])
        except FileNotFoundError:
            self.notes = []
            self.tasks = []
            self.reminders = []
            
    def save_data(self):
        """Save productivity data"""
        data = {
            'notes': self.notes,
            'tasks': self.tasks,
            'reminders': self.reminders,
            'last_updated': datetime.now().isoformat()
        }
        with open('data/config/productivity.json', 'w') as f:
            json.dump(data, f, indent=2)
            
    def add_note(self, content, category="general"):
        """Add a new note"""
        note = {
            'id': len(self.notes) + 1,
            'content': content,
            'category': category,
            'created': datetime.now().isoformat(),
            'tags': []
        }
        self.notes.append(note)
        self.save_data()
        return note
        
    def add_task(self, description, due_date=None, priority="medium"):
        """Add a new task"""
        task = {
            'id': len(self.tasks) + 1,
            'description': description,
            'due_date': due_date.isoformat() if due_date else None,
            'priority': priority,
            'completed': False,
            'created': datetime.now().isoformat()
        }
        self.tasks.append(task)
        self.save_data()
        return task
        
    def add_reminder(self, message, reminder_time):
        """Add a new reminder"""
        if isinstance(reminder_time, str):
            if reminder_time == 'now':
                reminder_time = datetime.now() + timedelta(minutes=1)
            else:
                # Parse time strings like "in 10 minutes" or "at 3 PM"
                reminder_time = self.parse_time_string(reminder_time)
                
        reminder = {
            'id': len(self.reminders) + 1,
            'message': message,
            'reminder_time': reminder_time.isoformat(),
            'triggered': False,
            'created': datetime.now().isoformat()
        }
        self.reminders.append(reminder)
        self.save_data()
        return reminder
        
    def parse_time_string(self, time_str):
        """Parse natural language time strings"""
        time_str = time_str.lower()
        now = datetime.now()
        
        if 'minute' in time_str:
            # "in 5 minutes"
            minutes = int(''.join(filter(str.isdigit, time_str)))
            return now + timedelta(minutes=minutes)
        elif 'hour' in time_str:
            # "in 2 hours"
            hours = int(''.join(filter(str.isdigit, time_str)))
            return now + timedelta(hours=hours)
        else:
            # Default: 1 hour from now
            return now + timedelta(hours=1)
            
    def get_pending_tasks(self):
        """Get pending tasks"""
        return [task for task in self.tasks if not task['completed']]
        
    def get_upcoming_reminders(self, hours=1):
        """Get upcoming reminders"""
        now = datetime.now()
        future = now + timedelta(hours=hours)
        
        upcoming = []
        for reminder in self.reminders:
            if reminder['triggered']:
                continue
                
            reminder_time = datetime.fromisoformat(reminder['reminder_time'])
            if now <= reminder_time <= future:
                upcoming.append(reminder)
                
        return sorted(upcoming, key=lambda x: x['reminder_time'])
        
    def start_reminder_checker(self):
        """Start background reminder checking"""
        def check_reminders():
            while self.assistant.is_running:
                try:
                    upcoming = self.get_upcoming_reminders(0.5)  # Next 30 minutes
                    for reminder in upcoming:
                        if not reminder['triggered']:
                            self.assistant.voice.speak(f"Reminder: {reminder['message']}")
                            reminder['triggered'] = True
                            self.save_data()
                            
                    threading.Event().wait(30)  # Check every 30 seconds
                except Exception as e:
                    print(f"Reminder checker error: {e}")
                    
        thread = threading.Thread(target=check_reminders, daemon=True)
        thread.start()
        
    def can_handle(self, command):
        """Check if this module can handle the command"""
        productivity_keywords = [
            'note', 'task', 'reminder', 'todo', 'remember',
            'list', 'remind me', 'add to', 'schedule'
        ]
        return any(keyword in command for keyword in productivity_keywords)
        
    def handle_command(self, command):
        """Handle productivity-related commands"""
        if 'note' in command:
            return self.handle_note_command(command)
            
        elif 'task' in command or 'todo' in command:
            return self.handle_task_command(command)
            
        elif 'remind' in command:
            return self.handle_reminder_command(command)
            
        elif 'list' in command:
            return self.handle_list_command(command)
            
        return None
        
    def handle_note_command(self, command):
        """Handle note-taking commands"""
        if 'take note' in command or 'add note' in command:
            # Extract note content
            if 'that' in command:
                content_start = command.find('that') + 5
            else:
                content_start = command.find('note') + 5
                
            content = command[content_start:].strip()
            
            if content:
                self.add_note(content)
                return f"Note added: {content}"
            else:
                return "What would you like me to note down?"
                
        return "I can help you take notes. Say 'take note that [your note]'"
        
    def handle_task_command(self, command):
        """Handle task management commands"""
        if 'add task' in command or 'new task' in command:
            # Extract task description
            if 'task' in command:
                desc_start = command.find('task') + 5
            else:
                desc_start = command.find('todo') + 5
                
            description = command[desc_start:].strip()
            
            if description:
                self.add_task(description)
                return f"Task added: {description}"
            else:
                return "What task would you like to add?"
                
        elif 'list tasks' in command:
            pending = self.get_pending_tasks()
            if not pending:
                return "You have no pending tasks!"
                
            response = "Your pending tasks:\n"
            for i, task in enumerate(pending[:5], 1):
                response += f"{i}. {task['description']}\n"
                
            return response
            
        return None
        
    def handle_reminder_command(self, command):
        """Handle reminder commands"""
        if 'remind me' in command:
            # Extract reminder details
            if 'to' in command:
                message_start = command.find('to') + 3
            elif 'about' in command:
                message_start = command.find('about') + 6
            else:
                message_start = command.find('remind me') + 10
                
            message = command[message_start:].strip()
            
            # Default: 1 hour from now
            reminder_time = datetime.now() + timedelta(hours=1)
            
            if 'in' in command:
                # "remind me in 10 minutes to take break"
                time_part = command.split('in')[1].split('to')[0].strip()
                reminder_time = self.parse_time_string(time_part)
                
            self.add_reminder(message, reminder_time)
            return f"Reminder set: {message}"
            
        return "I can set reminders. Say 'remind me to [action] in [time]'"
        
    def handle_list_command(self, command):
        """Handle list commands"""
        if 'notes' in command:
            if not self.notes:
                return "You have no notes yet."
                
            response = "Your recent notes:\n"
            for note in self.notes[-3:]:  # Last 3 notes
                response += f"- {note['content'][:50]}...\n"
                
            return response
            
        return None
        
    def shutdown(self):
        """Cleanup on shutdown"""
        self.save_data()