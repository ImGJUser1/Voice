# features/calendar_sync.py
"""
Calendar Sync Module for Hi Jamme Pro
Handles calendar integration and scheduling
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from utils.helpers import Helpers
import threading
import time

class CalendarSync:
    """Calendar synchronization and management class"""
    
    def __init__(self, assistant=None):
        self.assistant = assistant
        self.events: List[Dict] = self.load_events()
        self.calendars: Dict = self.load_calendars()
        self.sync_thread = None
        
    def load_calendars(self) -> Dict:
        """Load calendar configurations"""
        config_path = 'data/config/calendars.json'
        default_calendars = {
            'local': {'type': 'local', 'events': []}
        }
        return Helpers.safe_json_load(config_path, default_calendars)
    
    def load_events(self) -> List[Dict]:
        """Load events from file"""
        events_path = 'data/config/calendar_events.json'
        return Helpers.safe_json_load(events_path, [])
    
    def save_events(self) -> bool:
        """Save events to file"""
        events_path = 'data/config/calendar_events.json'
        return Helpers.safe_json_save(events_path, self.events)
    
    def save_calendars(self) -> bool:
        """Save calendars configuration"""
        config_path = 'data/config/calendars.json'
        return Helpers.safe_json_save(config_path, self.calendars)
    
    def initialize(self):
        """Initialize calendar sync"""
        self.start_calendar_sync()
        
    def add_event(self, title: str, start_time: datetime, end_time: Optional[datetime] = None, 
                  description: str = "", calendar: str = 'local') -> bool:
        """Add a new event to the calendar"""
        if end_time is None:
            end_time = start_time.replace(hour=start_time.hour + 1)
        
        event = {
            'id': len(self.events) + 1,
            'title': title,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'description': description,
            'calendar': calendar,
            'created': datetime.now().isoformat()
        }
        
        self.events.append(event)
        
        # Update calendar events if it exists
        if calendar in self.calendars:
            if 'events' not in self.calendars[calendar]:
                self.calendars[calendar]['events'] = []
            self.calendars[calendar]['events'].append(event['id'])
            self.save_calendars()
        
        return self.save_events()
    
    def get_upcoming_events(self, hours: int = 24) -> List[Dict]:
        """Get upcoming events within specified hours"""
        now = datetime.now()
        future = now + timedelta(hours=hours)
        
        upcoming = []
        for event in self.events:
            try:
                event_start = datetime.fromisoformat(event['start_time'])
                if now <= event_start <= future:
                    upcoming.append(event)
            except ValueError:
                # Skip invalid timestamps
                continue
                
        return sorted(upcoming, key=lambda x: x['start_time'])
    
    def can_handle(self, command: str) -> bool:
        """Check if this module can handle the command"""
        calendar_keywords = [
            'calendar', 'meeting', 'appointment', 'schedule', 'event',
            'what\'s on', 'what do i have', 'remind me about'
        ]
        command_lower = command.lower()
        return any(keyword in command_lower for keyword in calendar_keywords)
        
    def handle_command(self, command: str) -> Optional[str]:
        """Handle calendar-related commands"""
        command_lower = command.lower()
        
        if any(word in command_lower for word in ['add', 'create', 'schedule']):
            return self.handle_add_event(command)
            
        elif 'what' in command_lower and 'calendar' in command_lower:
            return self.handle_check_calendar(command)
            
        elif any(word in command_lower for word in ['next', 'upcoming']):
            return self.handle_upcoming_events(command)
            
        return None
        
    def handle_add_event(self, command: str) -> str:
        """Handle adding events via voice (simple parsing)"""
        command_lower = command.lower()
        
        if 'meeting' in command_lower:
            title = "Meeting"
        elif 'appointment' in command_lower:
            title = "Appointment"
        else:
            title = "Scheduled Event"
            
        # Default: 1 hour from now
        start_time = datetime.now() + timedelta(hours=1)
        
        if self.add_event(title, start_time):
            return f"✅ Added '{title}' to your calendar for {start_time.strftime('%I:%M %p')}"
        else:
            return "❌ Failed to add event to calendar"
        
    def handle_check_calendar(self, command: str) -> str:
        """Handle calendar queries"""
        events = self.get_upcoming_events(24)  # Next 24 hours
        
        if not events:
            return "📅 You have no events scheduled for the next 24 hours."
            
        response = "📅 Here are your upcoming events:\n"
        for event in events[:3]:  # Limit to 3 events
            try:
                event_time = datetime.fromisoformat(event['start_time'])
                response += f"• {event['title']} at {event_time.strftime('%I:%M %p')}"
                if event.get('description'):
                    response += f" - {event['description'][:50]}..."
                response += "\n"
            except ValueError:
                continue
                
        return response
        
    def handle_upcoming_events(self, command: str) -> str:
        """Handle upcoming events query"""
        events = self.get_upcoming_events(6)  # Next 6 hours
        
        if not events:
            return "⏰ No events in the next 6 hours."
            
        next_event = events[0]
        try:
            event_time = datetime.fromisoformat(next_event['start_time'])
            time_until = event_time - datetime.now()
            hours = int(time_until.total_seconds() // 3600)
            minutes = int((time_until.total_seconds() % 3600) // 60)
            
            time_str = f"{hours} hours and {minutes} minutes" if hours > 0 else f"{minutes} minutes"
            return f"⏰ Your next event '{next_event['title']}' is in {time_str}"
        except ValueError:
            return "⏰ Upcoming event time invalid."
    
    def start_calendar_sync(self):
        """Start background calendar synchronization"""
        if self.sync_thread and self.sync_thread.is_alive():
            return
            
        def sync_loop():
            while getattr(self.assistant, 'is_running', True):  # Fallback if no assistant
                try:
                    self.check_reminders()
                    time.sleep(300)  # Sync every 5 minutes
                except Exception as e:
                    print(f"Calendar sync error: {e}")
                    time.sleep(60)  # Wait 1 min on error
                    
        self.sync_thread = threading.Thread(target=sync_loop, daemon=True)
        self.sync_thread.start()
        print("🔄 Calendar sync started")
        
    def check_reminders(self):
        """Check for upcoming event reminders"""
        events = self.get_upcoming_events(1)  # Next hour
        now = datetime.now()
        
        for event in events:
            try:
                event_time = datetime.fromisoformat(event['start_time'])
                time_until = event_time - now
                
                # Remind 15 minutes before
                if timedelta(minutes=14) < time_until <= timedelta(minutes=15):
                    if self.assistant and hasattr(self.assistant, 'voice') and hasattr(self.assistant.voice, 'speak'):
                        self.assistant.voice.speak(
                            f"Reminder: You have '{event['title']}' in 15 minutes"
                        )
                    else:
                        print(f"Reminder: {event['title']} in 15 minutes")
                        
            except ValueError:
                continue
                
    def sync_with_external(self, service: str = "google") -> bool:
        """Sync with external calendar service (placeholder)"""
        print(f"🔄 Syncing calendar with {service}...")
        # TODO: Implement actual sync (e.g., google-api-python-client)
        # For now, just reload local events
        self.events = self.load_events()
        return True
    
    def shutdown(self):
        """Cleanup on shutdown"""
        self.save_events()
        self.save_calendars()
        print("🔄 Calendar sync stopped")