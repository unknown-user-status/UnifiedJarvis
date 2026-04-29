"""
Simple Voice Mode for UnifiedJarvis

Reliable voice interaction with sound output
"""

import sys
import os
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

import speech_recognition as sr
import pyttsx3
import time
from unifiedjarvis.speech.assistant import VoiceAssistant
from unifiedjarvis.engine.manager import get_engine_manager, EngineType


class SimpleVoiceMode:
    """Simple reliable voice mode"""
    
    def __init__(self, engine_type="gemini_live"):
        self.engine_type = engine_type
        self.assistant = None
        self.recognizer = sr.Recognizer()
        self.tts_engine = pyttsx3.init()
        self.setup_tts()
    
    def setup_tts(self):
        """Setup text-to-speech"""
        self.tts_engine.setProperty('rate', 150)
        self.tts_engine.setProperty('volume', 0.9)
        
        # Try to set a good voice
        voices = self.tts_engine.getProperty('voices')
        if voices:
            # Prefer English voices
            for voice in voices:
                if 'en' in voice.languages or 'English' in voice.name:
                    self.tts_engine.setProperty('voice', voice.id)
                    break
    
    def speak(self, text):
        """Speak text aloud"""
        print(f"🔊 Speaking: {text}")
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            print(f"❌ TTS Error: {e}")
    
    def listen(self):
        """Listen for user input"""
        with sr.Microphone() as source:
            print("🎙️ Listening...")
            try:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                print("🔍 Processing speech...")
                
                # Try Google Speech Recognition
                text = self.recognizer.recognize_google(audio)
                print(f"✅ You said: {text}")
                return text
            except sr.WaitTimeoutError:
                print("⏱️ Timeout - no speech detected")
                return None
            except sr.UnknownValueError:
                print("❌ Could not understand audio")
                return None
            except sr.RequestError as e:
                print(f"❌ Speech recognition error: {e}")
                return None
            except Exception as e:
                print(f"❌ Error: {e}")
                return None
    
    def get_response(self, user_input):
        """Get AI response"""
        try:
            if not self.assistant:
                print(f"🔧 Initializing assistant with {self.engine_type}...")
                manager = get_engine_manager()
                engine = manager.get_engine(self.engine_type)
                self.assistant = VoiceAssistant(engine)
            
            print(f"🤖 Getting response...")
            response = self.assistant.process_query(user_input)
            print(f"✅ Response: {response}")
            return response
        except Exception as e:
            print(f"❌ Error getting response: {e}")
            return f"I'm sorry, I encountered an error: {str(e)}"
    
    def run(self):
        """Run voice mode loop"""
        print("=" * 50)
        print("🎙️  UnifiedJarvis Voice Mode")
        print("=" * 50)
        print(f"🤖 Engine: {self.engine_type}")
        print("🎯 Speak clearly into your microphone")
        print("🛑 Press Ctrl+C to stop")
        print("=" * 50)
        print()
        
        # Test TTS
        print("🔊 Testing voice...")
        self.speak("Hello, I am ready to help you. How can I assist you today?")
        print()
        
        try:
            while True:
                user_input = self.listen()
                
                if not user_input:
                    continue
                
                # Check for exit commands
                if user_input.lower() in ['exit', 'quit', 'stop', 'bye', 'goodbye']:
                    print("👋 Goodbye!")
                    self.speak("Goodbye!")
                    break
                
                # Get and speak response
                response = self.get_response(user_input)
                self.speak(response)
                print()
                
        except KeyboardInterrupt:
            print("\n👋 Stopping voice mode...")
            self.speak("Goodbye!")
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Simple Voice Mode")
    parser.add_argument('--engine', default='gemini_live', 
                       choices=['gemini_live', 'ollama', 'openai', 'anthropic'],
                       help='AI engine to use')
    
    args = parser.parse_args()
    
    voice_mode = SimpleVoiceMode(args.engine)
    voice_mode.run()


if __name__ == "__main__":
    main()
