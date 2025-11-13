# features/communication.py
"""
Communication Module for Hi Jamme Pro
Handles email and messaging
"""

import smtplib
from email.mime.text import MIMEText  # Fixed: MIMEText (case-sensitive)
from utils.config import ConfigManager
from utils.helpers import Helpers

class CommunicationManager:
    """Handles sending emails and messages"""
    
    def __init__(self, assistant=None):
        self.assistant = assistant
        prefs = ConfigManager.get_user_preferences()
        self.email_config = prefs.get("email", {
            "smtp_server": "smtp.gmail.com",
            "port": 587,
            "from": "default@example.com",
            "password": ""  # Set in prefs
        })
    
    def initialize(self):
        """Initialize communication (placeholder)"""
        print("📧 Communication module ready")
    
    def can_handle(self, command: str) -> bool:
        """Check if this module can handle the command"""
        comm_keywords = ['email', 'message', 'send', 'text', 'contact', 'sms']
        return any(keyword in command.lower() for keyword in comm_keywords)
    
    def handle_command(self, command: str) -> str:
        """Handle communication commands"""
        if 'email' in command.lower():
            return self.handle_email(command)
        elif 'message' in command.lower() or 'text' in command.lower():
            return self.handle_message(command)
        return None
    
    def send_email(self, to: str, subject: str, body: str, from_email: str = None) -> bool:
        """Send an email"""
        if not from_email:
            from_email = self.email_config.get("from", "default@example.com")
        
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = from_email
        msg["To"] = to
        
        try:
            server = smtplib.SMTP(self.email_config.get("smtp_server", "smtp.gmail.com"), self.email_config.get("port", 587))
            server.starttls()
            server.login(from_email, self.email_config.get("password", ""))
            server.send_message(msg)
            server.quit()
            print(f"📧 Sent email to {to}: {subject}")
            return True
        except Exception as e:
            print(f"Email error: {e}")
            return False
    
    def handle_email(self, command: str) -> str:
        """Handle email commands (simple parsing)"""
        # Placeholder parsing: "send email to [to] about [subject]"
        parts = command.lower().split()
        if "to" in parts and len(parts) > 4:
            to_idx = parts.index("to") + 1
            subject_idx = parts.index("about") if "about" in parts else len(parts) - 1
            to = parts[to_idx]
            subject = " ".join(parts[subject_idx+1:])
            body = f"Message from {self.assistant.assistant_name}: {command}"
            
            if self.send_email(to, subject, body):
                return f"📧 Email sent to {to} about {subject}"
        return "❌ Could not parse email command. Try: 'send email to john@example.com about meeting'"
    
    def send_message(self, to: str, message: str, platform: str = "sms") -> bool:
        """Send a message (placeholder for SMS/Twilio)"""
        print(f"💬 Sent {platform} to {to}: {message}")
        # TODO: Integrate Twilio or similar (pip install twilio)
        return True
    
    def handle_message(self, command: str) -> str:
        """Handle message commands"""
        # Placeholder: "send message to [to] [msg]"
        parts = command.lower().split(maxsplit=4)
        if len(parts) >= 4 and "to" in parts:
            to_idx = parts.index("to") + 1
            to = parts[to_idx]
            msg = " ".join(parts[to_idx+1:]) if to_idx + 1 < len(parts) else "Hello!"
            
            if self.send_message(to, msg):
                return f"💬 Message sent to {to}"
        return "❌ Could not parse message. Try: 'send message to 1234567890 Hi there'"
    
    def shutdown(self):
        """Cleanup"""
        print("📧 Communication module shutdown")