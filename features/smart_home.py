# features/smart_home.py
import json
import paho.mqtt.client as mqtt
import ssl
import threading
import time
import os
from datetime import datetime
from pathlib import Path

class SmartHomeManager:
    """Smart home device control and management"""

    def __init__(self, assistant=None):
        self.assistant = assistant
        self.devices = {}
        self.schedules = []
        
        # Use proper data paths
        self.data_dir = Path("data")
        self.config_dir = self.data_dir / "config"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self.devices_file = self.config_dir / "devices.json"
        self.schedules_file = self.config_dir / "schedules.json"
        
        self.mqtt_client = None
        self.mqtt_connected = False
        self._shutdown = False

    def initialize(self):
        """Initialize smart home manager"""
        try:
            self.load_devices()
            self.load_schedules()
            self.setup_mqtt()
            
            # Start scheduler thread
            self.scheduler_thread = threading.Thread(target=self._schedule_runner, daemon=True)
            self.scheduler_thread.start()
            
            print("✅ Smart Home initialized")
            return True
        except Exception as e:
            print(f"❌ Smart Home initialization failed: {e}")
            return False

    def load_devices(self):
        """Load device configurations"""
        try:
            if self.devices_file.exists():
                with open(self.devices_file, 'r') as f:
                    content = f.read().strip()
                    if content:
                        self.devices = json.loads(content)
                        return
        except (json.JSONDecodeError, Exception) as e:
            print(f"Devices load error: {e}")
        
        # Default devices
        self.devices = {
            "Light": {"state": "OFF", "type": "switch"},
            "Fan": {"state": "OFF", "type": "switch"}
        }
        self.save_devices()

    def save_devices(self):
        """Save device states"""
        try:
            with open(self.devices_file, 'w') as f:
                json.dump(self.devices, f, indent=4)
        except Exception as e:
            print(f"Save devices error: {e}")

    def load_schedules(self):
        """Load scheduled tasks"""
        try:
            if self.schedules_file.exists():
                with open(self.schedules_file, 'r') as f:
                    self.schedules = json.load(f)
        except Exception as e:
            print(f"Schedules load error: {e}")
            self.schedules = []

    def save_schedules(self):
        """Save scheduled tasks"""
        try:
            with open(self.schedules_file, 'w') as f:
                json.dump(self.schedules, f, indent=4)
        except Exception as e:
            print(f"Schedules save error: {e}")

    def setup_mqtt(self):
        """Setup MQTT connection for IoT devices"""
        try:
            self.mqtt_client = mqtt.Client()
            self.mqtt_client.tls_set(tls_version=ssl.PROTOCOL_TLS)
            self.mqtt_client.username_pw_set("gjs0001@proton.me", "User.0001@")

            self.mqtt_client.on_connect = self.on_mqtt_connect
            self.mqtt_client.on_message = self.on_mqtt_message
            self.mqtt_client.on_disconnect = self.on_mqtt_disconnect

            self.mqtt_client.connect(
                "660432f97bbc4d798ad58a74814a9cb3.s1.eu.hivemq.cloud", 8883
            )
            self.mqtt_client.loop_start()
            return True
            
        except Exception as e:
            print(f"MQTT setup failed: {e}")
            return False

    def on_mqtt_connect(self, client, userdata, flags, rc):
        """MQTT connection callback"""
        if rc == 0:
            self.mqtt_connected = True
            client.subscribe("hijamme/device")
            print("✅ Smart Home MQTT Connected")
            
            # Notify assistant if available
            if self.assistant and hasattr(self.assistant, 'add_log'):
                self.assistant.add_log("Smart Home: MQTT Connected")
        else:
            print(f"❌ Smart Home MQTT Connection failed with code {rc}")

    def on_mqtt_disconnect(self, client, userdata, rc):
        """MQTT disconnect callback"""
        self.mqtt_connected = False
        print("❌ Smart Home MQTT Disconnected")

    def on_mqtt_message(self, client, userdata, msg):
        """MQTT message callback"""
        try:
            payload = msg.payload.decode().upper()
            print(f"Smart Home MQTT Message: {payload}")
            
            for dev_name, device_data in self.devices.items():
                if dev_name.upper() in payload:
                    if "ON" in payload:
                        self.devices[dev_name]["state"] = "ON"
                        self.save_devices()
                        self._notify_device_change(dev_name, "ON")
                    elif "OFF" in payload:
                        self.devices[dev_name]["state"] = "OFF" 
                        self.save_devices()
                        self._notify_device_change(dev_name, "OFF")
                        
        except Exception as e:
            print(f"Smart Home MQTT message error: {e}")

    def _notify_device_change(self, device_name, state):
        """Notify about device state changes"""
        # Update GUI if available
        if self.assistant and hasattr(self.assistant, 'refresh_devices'):
            self.assistant.refresh_devices()
            
        # Add log entry if available
        if self.assistant and hasattr(self.assistant, 'add_log'):
            self.assistant.add_log(f"Smart Home: {device_name} turned {state}")

    def control_device(self, device_name, action):
        """Control a smart device"""
        device_name = device_name.title()
        
        if device_name not in self.devices:
            return f"Device {device_name} not found"

        action = action.upper()
        if action in ['ON', 'OFF']:
            try:
                # Update local state first
                self.devices[device_name]["state"] = action
                self.save_devices()
                
                # Send MQTT command
                if self.mqtt_connected and self.mqtt_client:
                    self.mqtt_client.publish("hijamme/device", f"{device_name.upper()}_{action}")
                    result = f"{device_name} turned {action}"
                else:
                    result = f"{device_name} turned {action} (MQTT offline)"
                
                # Notify change
                self._notify_device_change(device_name, action)
                
                # Log to memory if available
                if self.assistant and hasattr(self.assistant, 'ingestor'):
                    self.assistant.ingestor.log_app_activity("device_control", f"Turned {device_name} {action}")
                
                return result
                
            except Exception as e:
                return f"Failed to control {device_name}: {e}"
        else:
            return f"Invalid action: {action}"

    def get_device_status(self, device_name=None):
        """Get device status"""
        if device_name:
            device_name = device_name.title()
            if device_name in self.devices:
                return self.devices[device_name]["state"]
            return "Device not found"
        else:
            return {name: data["state"] for name, data in self.devices.items()}

    def add_device(self, device_name):
        """Add a new device"""
        device_name = device_name.title()
        if device_name not in self.devices:
            self.devices[device_name] = {"state": "OFF", "type": "switch"}
            self.save_devices()
            
            if self.assistant and hasattr(self.assistant, 'add_log'):
                self.assistant.add_log(f"Smart Home: Added device {device_name}")
                
            return f"Device {device_name} added"
        else:
            return f"Device {device_name} already exists"

    def remove_device(self, device_name):
        """Remove a device"""
        device_name = device_name.title()
        if device_name in self.devices:
            del self.devices[device_name]
            self.save_devices()
            
            if self.assistant and hasattr(self.assistant, 'add_log'):
                self.assistant.add_log(f"Smart Home: Removed device {device_name}")
                
            return f"Device {device_name} removed"
        else:
            return f"Device {device_name} not found"

    def add_schedule(self, device_name, action, schedule_time):
        """Add a schedule"""
        schedule = {
            'device': device_name.title(),
            'action': action.upper(),
            'time': schedule_time.strip()
        }
        self.schedules.append(schedule)
        self.save_schedules()
        
        if self.assistant and hasattr(self.assistant, 'add_log'):
            self.assistant.add_log(f"Smart Home: Scheduled {device_name} {action} at {schedule_time}")
            
        return f"Scheduled {device_name} to turn {action} at {schedule_time}"

    def _schedule_runner(self):
        """Background thread to run scheduled tasks"""
        while not self._shutdown:
            try:
                now = datetime.now().strftime('%H:%M')
                for schedule in self.schedules[:]:  # Copy for safe iteration
                    if schedule['time'] == now:
                        self.control_device(schedule['device'], schedule['action'])
                time.sleep(60)  # Check every minute
            except Exception as e:
                print(f"Schedule runner error: {e}")
                time.sleep(60)

    def can_handle(self, command):
        """Check if this module can handle the command"""
        smart_home_keywords = [
            'turn on', 'turn off', 'light', 'fan', 'device',
            'smart home', 'iot', 'switch', 'lamp', 'schedule',
            'bulb', 'led', 'appliance'
        ]
        command_lower = command.lower()
        return any(keyword in command_lower for keyword in smart_home_keywords)

    def handle_command(self, command):
        """Handle smart home commands"""
        command_lower = command.lower()

        # Schedule commands
        if 'schedule' in command_lower:
            import re
            match = re.search(r'schedule (.+?) (on|off) at (\d{1,2}:\d{2})', command_lower)
            if match:
                device_name = match.group(1).title()
                action = match.group(2)
                time_str = match.group(3)
                return self.add_schedule(device_name, action, time_str)

        # Device control commands
        for device_name in self.devices:
            if device_name.lower() in command_lower:
                if 'on' in command_lower:
                    return self.control_device(device_name, 'ON')
                elif 'off' in command_lower:
                    return self.control_device(device_name, 'OFF')

        # Add device command
        if 'add device' in command_lower:
            device_name = command_lower.replace('add device', '').strip()
            if device_name:
                return self.add_device(device_name)

        # List devices command
        if 'list devices' in command_lower or 'devices' in command_lower:
            if not self.devices:
                return "No devices configured"

            response = "Your smart devices:\n"
            for name, data in self.devices.items():
                response += f"- {name}: {data['state']}\n"
            return response

        return "I can help with device control. Try 'turn on light' or 'add device TV'"

    def get_devices_for_gui(self):
        """Get devices in format for GUI display"""
        return {name: data["state"] for name, data in self.devices.items()}

    def shutdown(self):
        """Cleanup on shutdown"""
        self._shutdown = True
        if self.mqtt_client:
            self.mqtt_client.loop_stop()
            self.mqtt_client.disconnect()
        print("🔴 Smart Home shutdown")