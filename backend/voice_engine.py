"""
JARVIS Voice Engine - Speech Recognition & Text-to-Speech
"""
import speech_recognition as sr
import pyttsx3
import threading
import queue
import json
import time
import os


class VoiceEngine:
    def __init__(self):
        # Text-to-Speech Engine
        self.tts_engine = pyttsx3.init()
        self._configure_tts()
        
        # Speech Recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # State
        self.is_listening = False
        self.wake_word = "jarvis"
        self.speech_queue = queue.Queue()
        self.tts_lock = threading.Lock()

        # Calibrate microphone
        self._calibrate()

    def _configure_tts(self):
        """Configure TTS voice settings"""
        voices = self.tts_engine.getProperty('voices')
        
        # Try to find a good voice
        for voice in voices:
            if 'david' in voice.name.lower() or 'male' in voice.name.lower():
                self.tts_engine.setProperty('voice', voice.id)
                break
        else:
            if voices:
                self.tts_engine.setProperty('voice', voices[0].id)

        self.tts_engine.setProperty('rate', 180)    # Speed
        self.tts_engine.setProperty('volume', 0.9)   # Volume

    def _calibrate(self):
        """Calibrate microphone for ambient noise"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(
                    source, duration=1
                )
        except Exception as e:
            print(f"Microphone calibration error: {e}")

    def get_available_voices(self) -> list:
        """Get list of available TTS voices"""
        voices = self.tts_engine.getProperty('voices')
        return [
            {
                "id": voice.id,
                "name": voice.name,
                "languages": voice.languages
            }
            for voice in voices
        ]

    def set_voice(self, voice_id: str):
        """Set TTS voice by ID"""
        self.tts_engine.setProperty('voice', voice_id)
        return "Voice updated."

    def set_speech_rate(self, rate: int):
        """Set TTS speech rate"""
        self.tts_engine.setProperty('rate', rate)
        return f"Speech rate set to {rate}."

    def speak(self, text: str):
        """Speak text using TTS"""
        def _speak():
            with self.tts_lock:
                try:
                    engine = pyttsx3.init()
                    # Copy settings
                    engine.setProperty(
                        'voice',
                        self.tts_engine.getProperty('voice')
                    )
                    engine.setProperty(
                        'rate',
                        self.tts_engine.getProperty('rate')
                    )
                    engine.setProperty(
                        'volume',
                        self.tts_engine.getProperty('volume')
                    )
                    engine.say(text)
                    engine.runAndWait()
                    engine.stop()
                except Exception as e:
                    print(f"TTS Error: {e}")

        thread = threading.Thread(target=_speak, daemon=True)
        thread.start()
        return "Speaking..."

    def listen(self, timeout=5, phrase_limit=15) -> dict:
        """Listen for speech and return text"""
        try:
            with self.microphone as source:
                self.is_listening = True
                print("🎤 Listening...")
                
                audio = self.recognizer.listen(
                    source, timeout=timeout,
                    phrase_time_limit=phrase_limit
                )
                self.is_listening = False

                # Try Google Speech Recognition
                try:
                    text = self.recognizer.recognize_google(audio)
                    return {
                        "success": True,
                        "text": text,
                        "engine": "google"
                    }
                except sr.UnknownValueError:
                    return {
                        "success": False,
                        "error": "Could not understand audio"
                    }
                except sr.RequestError as e:
                    # Fallback - try offline
                    try:
                        text = self.recognizer.recognize_sphinx(audio)
                        return {
                            "success": True,
                            "text": text,
                            "engine": "sphinx"
                        }
                    except Exception:
                        return {
                            "success": False,
                            "error": f"Recognition service error: {e}"
                        }

        except sr.WaitTimeoutError:
            self.is_listening = False
            return {
                "success": False,
                "error": "Listening timed out"
            }
        except Exception as e:
            self.is_listening = False
            return {
                "success": False,
                "error": str(e)
            }

    def listen_continuous(self, callback):
        """Continuously listen for commands"""
        def _listen_loop():
            while self.is_listening:
                result = self.listen(timeout=3, phrase_limit=10)
                if result["success"]:
                    callback(result["text"])
                time.sleep(0.1)

        self.is_listening = True
        thread = threading.Thread(target=_listen_loop, daemon=True)
        thread.start()

    def stop_listening(self):
        """Stop continuous listening"""
        self.is_listening = False
        return "Stopped listening."

    def listen_for_wake_word(self, callback):
        """Listen for wake word then process command"""
        def _wake_loop():
            while True:
                result = self.listen(timeout=2, phrase_limit=5)
                if result["success"]:
                    text = result["text"].lower()
                    if self.wake_word in text:
                        # Remove wake word from command
                        command = text.replace(self.wake_word, "").strip()
                        if command:
                            callback(command)
                        else:
                            self.speak("Yes, sir?")
                            # Listen for the actual command
                            cmd_result = self.listen(timeout=5)
                            if cmd_result["success"]:
                                callback(cmd_result["text"])
                time.sleep(0.1)

        thread = threading.Thread(target=_wake_loop, daemon=True)
        thread.start()