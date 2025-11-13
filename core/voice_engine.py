# core/voice_engine.py
"""
Advanced voice recognition and text-to-speech engine with personalized greetings and sounddevice fallback
"""

import speech_recognition as sr
import pyttsx3
import sounddevice as sd
import soundfile as sf
import numpy as np
import queue
import threading
import time
import random
from datetime import datetime

class VoiceEngine:
    """Advanced voice recognition and text-to-speech engine with personalized greetings"""

    def __init__(self, assistant_name="Jamme"):
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        self.audio_queue = queue.Queue()
        self.is_recording = False
        self.is_speaking = False
        self.assistant_name = assistant_name
        self.callbacks = {
            'on_listening_start': [],
            'on_listening_end': [],
            'on_speaking_start': [],
            'on_speaking_end': [],
            'on_command_recognized': [],
            'on_greeting_triggered': []
        }

        self.setup_voice()
        print("🔊 Voice engine initialized")

    def setup_voice(self):
        """Setup voice properties"""
        voices = self.engine.getProperty('voices')
        if len(voices) > 1:
            self.engine.setProperty('voice', voices[1].id)  # Female voice
        else:
            self.engine.setProperty('voice', voices[0].id)
        self.engine.setProperty('rate', 165)
        self.engine.setProperty('volume', 0.8)

    def set_assistant_name(self, name):
        """Update assistant name for personalized greetings"""
        self.assistant_name = name

    def get_personalized_greeting(self, assistant_name=None):
        """Get personalized greeting with assistant name"""
        name = assistant_name or self.assistant_name
        current_hour = datetime.now().hour

        # Time-based greetings
        if 5 <= current_hour < 12:
            time_greetings = [
                f"Good morning! I'm {name}, your personal assistant. How can I help you today?",
                f"Morning! {name} here, ready to start the day with you!",
                f"Rise and shine! I'm {name}, what would you like to accomplish today?"
            ]
        elif 12 <= current_hour < 17:
            time_greetings = [
                f"Good afternoon! I'm {name}, how can I assist you?",
                f"Afternoon! {name} here, what can I do for you?",
                f"Hello there! I'm {name}, your trusty assistant for the afternoon."
            ]
        elif 17 <= current_hour < 21:
            time_greetings = [
                f"Good evening! I'm {name}, ready to help you unwind.",
                f"Evening! {name} here, how was your day?",
                f"Hello! I'm {name}, your evening companion. What would you like to do?"
            ]
        else:
            time_greetings = [
                f"Hello! I'm {name}, still up and running to help you!",
                f"Hi there! {name} here, ready for some late-night assistance!",
                f"Greetings! I'm {name}, your night owl assistant."
            ]

        # General greetings
        general_greetings = [
            f"Hello! I'm {name}, your all-round voice assistant. How can I help you today?",
            f"Hi there! I'm {name}, ready to assist you!",
            f"Hey! {name} here. What can I do for you?",
            f"Greetings! I'm {name}, your personal assistant. How may I help?",
            f"Welcome! I'm {name}, at your service! What would you like to do?",
            f"Hi! I'm {name}, your digital companion. How can I make your day better?",
            f"Hello there! {name} reporting for duty! What's on your mind?"
        ]

        # Combine time-based and general greetings
        all_greetings = time_greetings + general_greetings
        return random.choice(all_greetings)

    def get_contextual_greeting(self, context=None):
        """Get contextual greeting based on situation"""
        name = self.assistant_name

        contextual_greetings = {
            'wake_word': [
                f"Yes? {name} here, listening...",
                f"I'm listening, {name} at your service!",
                f"Hello! {name} is ready for your command.",
                f"Hi there! What can I help you with?"
            ],
            'returning_user': [
                f"Welcome back! {name} here, good to see you again!",
                f"Hello again! {name} ready to assist you.",
                f"Hi! {name} back online. How can I help?"
            ],
            'first_time': [
                f"Welcome! I'm {name}, your new personal assistant. Let's get started!",
                f"Hello! I'm {name}, pleased to meet you! How can I assist you today?",
                f"Greetings! I'm {name}, your AI companion. Ready to help!"
            ],
            'long_absence': [
                f"Welcome back! {name} here, it's been a while! How have you been?",
                f"Hello again! {name} missed you. What would you like to do today?",
                f"Long time no see! {name} ready to catch up and assist you."
            ]
        }

        if context in contextual_greetings:
            return random.choice(contextual_greetings[context])
        else:
            return self.get_personalized_greeting()

    def add_callback(self, event, callback):
        """Add event callback"""
        if event in self.callbacks:
            self.callbacks[event].append(callback)

    def remove_callback(self, event, callback):
        """Remove event callback"""
        if event in self.callbacks:
            if callback in self.callbacks[event]:
                self.callbacks[event].remove(callback)

    def trigger_callbacks(self, event, *args):
        """Trigger event callbacks"""
        for callback in self.callbacks.get(event, []):
            try:
                callback(*args)
            except Exception as e:
                print(f"Callback error for {event}: {e}")

    def audio_callback(self, indata, frames, time_info, status):
        """Audio input callback for sounddevice"""
        if status:
            print(f"Audio status: {status}")
        self.audio_queue.put(indata.copy())

    def record_audio(self, duration=5, sample_rate=16000):
        """Record audio using sounddevice"""
        self.is_recording = True
        self.trigger_callbacks('on_listening_start')

        recorded_audio = []
        try:
            with sd.InputStream(
                samplerate=sample_rate,
                channels=1,
                dtype='int16',
                callback=self.audio_callback,
                blocksize=1024
            ):
                start_time = time.time()
                while (time.time() - start_time) < duration and self.is_recording:
                    try:
                        data = self.audio_queue.get(timeout=1)
                        recorded_audio.append(data)
                    except queue.Empty:
                        continue

            if recorded_audio:
                audio_data = np.concatenate(recorded_audio, axis=0)
                return audio_data, sample_rate

        except Exception as e:
            print(f"Recording error: {e}")
        finally:
            self.is_recording = False
            self.trigger_callbacks('on_listening_end')

        return None, sample_rate

    def listen_for_wake_word(self, timeout=5):
        """Listen specifically for wake word with assistant name"""
        command = self.listen(timeout)
        if command:
            wake_phrase = f"hi {self.assistant_name.lower()}"
            if wake_phrase in command.lower():
                # Extract command after wake word
                clean_command = command.lower().replace(wake_phrase, "").strip()
                self.trigger_callbacks('on_greeting_triggered', self.assistant_name)
                return clean_command
        return ""

    def listen(self, timeout=5):
        """Listen for voice command with fallback methods"""
        # Try sounddevice first
        audio_data, sample_rate = self.record_audio(duration=timeout)

        if audio_data is not None:
            try:
                # Convert to speech_recognition AudioData format
                audio_data_int16 = audio_data.astype(np.int16)
                audio_source = sr.AudioData(audio_data_int16.tobytes(), sample_rate, 2)

                command = self.recognizer.recognize_google(audio_source).lower()
                self.trigger_callbacks('on_command_recognized', command)
                return command
            except sr.UnknownValueError:
                return ""
            except sr.RequestError as e:
                print(f"Speech recognition error: {e}")

        # Fallback to microphone
        try:
            with sr.Microphone() as source:
                self.trigger_callbacks('on_listening_start')
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=timeout)
                command = self.recognizer.recognize_google(audio).lower()
                self.trigger_callbacks('on_listening_end')
                self.trigger_callbacks('on_command_recognized', command)
                return command
        except sr.WaitTimeoutError:
            self.trigger_callbacks('on_listening_end')
            return ""
        except sr.UnknownValueError:
            self.trigger_callbacks('on_listening_end')
            return ""
        except Exception as e:
            print(f"Fallback listening error: {e}")
            self.trigger_callbacks('on_listening_end')
            return ""

    def speak_greeting(self, context=None, wait=True):
        """Speak a personalized greeting"""
        greeting = self.get_contextual_greeting(context)
        self.speak(greeting, wait)
        return greeting

    def speak(self, text, wait=True):
        """Convert text to speech"""
        if not text:
            return

        self.is_speaking = True
        self.trigger_callbacks('on_speaking_start', text)

        def _speak():
            try:
                self.engine.say(text)
                if wait:
                    self.engine.runAndWait()
            except Exception as e:
                print(f"Speech error: {e}")
            finally:
                self.is_speaking = False
                self.trigger_callbacks('on_speaking_end')

        # Run in thread to avoid blocking
        if wait:
            _speak()
        else:
            thread = threading.Thread(target=_speak, daemon=True)
            thread.start()

    def speak_with_delay(self, text, delay=0.5):
        """Speak with a delay for more natural conversation flow"""
        def _delayed_speak():
            time.sleep(delay)
            self.speak(text)

        thread = threading.Thread(target=_delayed_speak, daemon=True)
        thread.start()

    def stop_speaking(self):
        """Stop current speech"""
        self.engine.stop()
        self.is_speaking = False
        self.trigger_callbacks('on_speaking_end')

    def stop_listening(self):
        """Stop current listening"""
        self.is_recording = False

    def set_voice_properties(self, rate=None, volume=None, voice_index=None):
        """Set voice properties"""
        if rate is not None:
            self.engine.setProperty('rate', rate)
        if volume is not None:
            self.engine.setProperty('volume', max(0.0, min(1.0, volume)))
        if voice_index is not None:
            voices = self.engine.getProperty('voices')
            if 0 <= voice_index < len(voices):
                self.engine.setProperty('voice', voices[voice_index].id)

    def get_voice_properties(self):
        """Get current voice properties"""
        return {
            'rate': self.engine.getProperty('rate'),
            'volume': self.engine.getProperty('volume'),
            'voice': self.engine.getProperty('voice'),
            'assistant_name': self.assistant_name
        }

    def save_audio_to_file(self, audio_data, sample_rate, filename):
        """Save recorded audio to file"""
        try:
            sf.write(filename, audio_data, sample_rate)
            return True
        except Exception as e:
            print(f"Audio save error: {e}")
            return False

    def get_voice_stats(self):
        """Get voice engine statistics"""
        return {
            'is_recording': self.is_recording,
            'is_speaking': self.is_speaking,
            'audio_queue_size': self.audio_queue.qsize(),
            'callbacks_registered': sum(len(cbs) for cbs in self.callbacks.values()),
            'assistant_name': self.assistant_name,
            'voice_properties': self.get_voice_properties()
        }

    def test_voice(self):
        """Test voice synthesis with personalized message"""
        test_message = f"Hello! This is {self.assistant_name}. My voice system is working perfectly!"
        self.speak(test_message)
        return test_message

    def get_available_voices(self):
        """Get list of available voices"""
        voices = self.engine.getProperty('voices')
        return [{
            'id': i,
            'name': voice.name,
            'gender': 'female' if 'female' in voice.name.lower() or 'zira' in voice.name.lower() else 'male'
        } for i, voice in enumerate(voices)]
