# utils/helpers.py
import os
import json
import time
from datetime import datetime, timedelta
import threading
from typing import Any, Dict, List, Optional

class Helpers:
    """Utility helper functions for Hi Jamme Pro"""
    
    @staticmethod
    def safe_json_load(file_path: str, default: Any = None) -> Any:
        """Safely load JSON file with error handling"""
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (json.JSONDecodeError, Exception) as e:
            print(f"JSON load error for {file_path}: {e}")
        return default if default is not None else {}
    
    @staticmethod
    def safe_json_save(file_path: str, data: Any) -> bool:
        """Safely save data to JSON file"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"JSON save error for {file_path}: {e}")
            return False
    
    @staticmethod
    def format_timestamp(timestamp: Optional[str] = None) -> str:
        """Format timestamp for display"""
        if timestamp is None:
            dt = datetime.now()
        else:
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            except:
                dt = datetime.now()
        
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    
    @staticmethod
    def parse_natural_time(time_str: str) -> Optional[datetime]:
        """Parse natural language time strings"""
        time_str = time_str.lower().strip()
        now = datetime.now()
        
        try:
            if time_str in ['now', 'immediately']:
                return now + timedelta(seconds=30)
            elif time_str.startswith('in '):
                # "in 5 minutes", "in 2 hours"
                parts = time_str[3:].split()
                if len(parts) >= 2:
                    amount = int(parts[0])
                    unit = parts[1]
                    
                    if 'minute' in unit:
                        return now + timedelta(minutes=amount)
                    elif 'hour' in unit:
                        return now + timedelta(hours=amount)
                    elif 'day' in unit:
                        return now + timedelta(days=amount)
                    elif 'week' in unit:
                        return now + timedelta(weeks=amount)
            elif 'tomorrow' in time_str:
                tomorrow = now + timedelta(days=1)
                if 'morning' in time_str:
                    return tomorrow.replace(hour=9, minute=0, second=0)
                elif 'afternoon' in time_str:
                    return tomorrow.replace(hour=14, minute=0, second=0)
                elif 'evening' in time_str:
                    return tomorrow.replace(hour=18, minute=0, second=0)
                else:
                    return tomorrow.replace(hour=9, minute=0, second=0)
            elif 'today' in time_str:
                if 'morning' in time_str:
                    return now.replace(hour=9, minute=0, second=0)
                elif 'afternoon' in time_str:
                    return now.replace(hour=14, minute=0, second=0)
                elif 'evening' in time_str:
                    return now.replace(hour=18, minute=0, second=0)
            
            # Try to parse as specific time "at 3 PM"
            if 'at ' in time_str:
                time_part = time_str.split('at ')[1]
                return Helpers.parse_specific_time(time_part, now)
                
        except Exception as e:
            print(f"Time parsing error for '{time_str}': {e}")
        
        # Default: 1 hour from now
        return now + timedelta(hours=1)
    
    @staticmethod
    def parse_specific_time(time_str: str, reference_date: datetime) -> datetime:
        """Parse specific time like '3 PM' or '14:30'"""
        time_str = time_str.upper().strip()
        
        try:
            # Handle 12-hour format
            if 'AM' in time_str or 'PM' in time_str:
                time_part = time_str.replace('AM', '').replace('PM', '').strip()
                hours, minutes = map(int, time_part.split(':')) if ':' in time_part else (int(time_part), 0)
                
                if 'PM' in time_str and hours < 12:
                    hours += 12
                elif 'AM' in time_str and hours == 12:
                    hours = 0
                    
                return reference_date.replace(hour=hours, minute=minutes, second=0, microsecond=0)
            
            # Handle 24-hour format
            elif ':' in time_str:
                hours, minutes = map(int, time_str.split(':'))
                return reference_date.replace(hour=hours, minute=minutes, second=0, microsecond=0)
                
        except Exception as e:
            print(f"Specific time parsing error for '{time_str}': {e}")
        
        # Default: current time
        return reference_date
    
    @staticmethod
    def humanize_duration(seconds: int) -> str:
        """Convert seconds to human-readable duration"""
        if seconds < 60:
            return f"{seconds} seconds"
        elif seconds < 3600:
            minutes = seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''}"
        elif seconds < 86400:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours} hour{'s' if hours != 1 else ''} {minutes} minute{'s' if minutes != 1 else ''}"
        else:
            days = seconds // 86400
            return f"{days} day{'s' if days != 1 else ''}"
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 100, ellipsis: str = "...") -> str:
        """Truncate text to maximum length"""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(ellipsis)] + ellipsis
    
    @staticmethod
    def extract_entities(text: str) -> Dict[str, List[str]]:
        """Extract basic entities from text (simplified)"""
        entities = {
            'times': [],
            'dates': [],
            'locations': [],
            'people': [],
            'actions': []
        }
        
        # Simple keyword-based extraction (in real implementation, use NLP)
        time_keywords = ['morning', 'afternoon', 'evening', 'night', 'today', 'tomorrow']
        date_keywords = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        action_keywords = ['remind', 'schedule', 'create', 'add', 'set', 'turn', 'play', 'search']
        
        words = text.lower().split()
        
        for word in words:
            if word in time_keywords:
                entities['times'].append(word)
            elif word in date_keywords:
                entities['dates'].append(word)
            elif word in action_keywords:
                entities['actions'].append(word)
        
        return entities
    
    @staticmethod
    def is_audio_file(filename: str) -> bool:
        """Check if file is an audio file"""
        audio_extensions = {'.wav', '.mp3', '.m4a', '.flac', '.aac', '.ogg'}
        return any(filename.lower().endswith(ext) for ext in audio_extensions)
    
    @staticmethod
    def is_image_file(filename: str) -> bool:
        """Check if file is an image file"""
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}
        return any(filename.lower().endswith(ext) for ext in image_extensions)
    
    @staticmethod
    def get_file_size(file_path: str) -> str:
        """Get human-readable file size"""
        try:
            size = os.path.getsize(file_path)
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
            return f"{size:.1f} TB"
        except:
            return "Unknown"
    
    @staticmethod
    def run_in_background(func, *args, **kwargs):
        """Run function in background thread"""
        thread = threading.Thread(target=func, args=args, kwargs=kwargs, daemon=True)
        thread.start()
        return thread
    
    @staticmethod
    def debounce(wait_time: float):
        """Decorator to debounce function calls"""
        def decorator(func):
            last_called = [0.0]
            
            def debounced(*args, **kwargs):
                current_time = time.time()
                if current_time - last_called[0] >= wait_time:
                    last_called[0] = current_time
                    return func(*args, **kwargs)
            return debounced
        return decorator
    
    @staticmethod
    def retry(max_attempts: int = 3, delay: float = 1.0, backoff: float = 2.0):
        """Decorator to retry function on exception"""
        def decorator(func):
            def retried(*args, **kwargs):
                attempts = 0
                current_delay = delay
                
                while attempts < max_attempts:
                    try:
                        return func(*args, **kwargs)
                    except Exception as e:
                        attempts += 1
                        if attempts == max_attempts:
                            raise e
                        time.sleep(current_delay)
                        current_delay *= backoff
            return retried
        return decorator