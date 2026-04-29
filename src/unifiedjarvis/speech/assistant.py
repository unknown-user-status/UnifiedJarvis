"""
Voice Assistant for UnifiedJarvis

Complete voice interaction loop combining Gemini Live engine,
audio pipeline, and tool calling for hands-free voice interaction.
"""

import asyncio
import numpy as np
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import json

from ..engine import GeminiLiveEngine, get_engine_manager
from ..speech import AudioPipeline, VoiceActivityDetector
from ..tools import get_tool_registry, Tool
from ..config import get_config
from ..memory import (
    load_memory,
    format_memory_for_prompt,
    get_conversation_history,
    add_message,
    save_conversation,
)


@dataclass
class VoiceAssistantConfig:
    """Configuration for voice assistant"""
    silence_threshold: float = 0.018
    silence_duration: float = 1.2
    sample_rate: int = 16000
    chunk_duration: float = 0.5
    max_recording_duration: float = 30.0
    auto_shutdown: bool = False
    shutdown_phrase: str = "shutdown"


class VoiceAssistant:
    """
    Complete voice assistant combining Jarvis-MK37's voice capabilities
    with OpenJarvis's modular architecture.
    
    Provides always-on voice interaction with:
    - Real-time audio processing
    - Voice Activity Detection
    - Gemini Live API integration
    - Tool calling
    - Conversation memory
    """
    
    def __init__(self, config: Optional[VoiceAssistantConfig] = None):
        self.config = config or VoiceAssistantConfig()
        
        # Initialize components
        self.audio_pipeline = AudioPipeline()
        self.vad = VoiceActivityDetector(
            threshold=self.config.silence_threshold,
            silence_duration=self.config.silence_duration
        )
        
        # Get engine manager and primary engine
        self.engine_manager = get_engine_manager()
        
        # Load configuration
        unified_config = get_config()
        if unified_config.voice.enabled:
            self.config.silence_threshold = unified_config.voice.energy_threshold
            self.config.silence_duration = unified_config.voice.silence_duration
            self.config.sample_rate = unified_config.voice.sample_rate
        
        # Tool registry
        self.tool_registry = get_tool_registry()
        
        # Memory systems
        self._long_term_memory = load_memory()
        self._conversation_history = get_conversation_history()
        self._is_running = False
        self._current_engine: Optional[Any] = None
        self._session: Optional[Any] = None
    
    async def initialize(self) -> None:
        """Initialize the voice assistant"""
        print("🎙️  Initializing Voice Assistant...")
        
        # Check engine availability
        available_engines = self.engine_manager.list_available_engines()
        print(f"✓ Available engines: {', '.join(available_engines)}")
        
        # Get primary engine (prefer Gemini Live for voice)
        try:
            self._current_engine = self.engine_manager.get_engine("gemini_live")
            print(f"✓ Using Gemini Live engine")
        except ValueError:
            print("⚠ Gemini Live not available, trying fallback...")
            self._current_engine = self.engine_manager.get_engine()
            print(f"✓ Using {type(self._current_engine).__name__}")
        
        # Calibrate VAD with ambient noise
        print("🔊 Calibrating microphone...")
        await self._calibrate_vad()
        print(f"✓ VAD threshold: {self.config.silence_threshold:.4f}")
        
        print("✓ Voice Assistant initialized")
    
    async def _calibrate_vad(self) -> None:
        """Calibrate VAD with ambient noise samples"""
        noise_samples = []
        
        # Collect noise samples
        for _ in range(5):
            chunk = await self.audio_pipeline.record_chunk(0.5)
            noise_samples.append(chunk)
            await asyncio.sleep(0.1)
        
        # Calibrate threshold
        new_threshold = self.vad.calibrate_threshold(noise_samples)
        self.config.silence_threshold = new_threshold
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with memory context"""
        base_prompt = """You are a helpful AI voice assistant. You can:
- Answer questions and provide information
- Use tools to perform actions when requested
- Remember information about the user across conversations
- Speak naturally and conversationally

Keep responses concise and suitable for voice interaction."""
        
        # Add long-term memory context
        memory_context = format_memory_for_prompt(self._long_term_memory)
        if memory_context:
            base_prompt += "\n\n" + memory_context
        
        # Add recent conversation context
        recent_context = self._conversation_history.get_recent_context(max_messages=5)
        if recent_context:
            base_prompt += "\n\n[RECENT CONVERSATION]\n"
            for msg in recent_context:
                role = msg["role"].upper()
                content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
                base_prompt += f"{role}: {content}\n"
        
        return base_prompt
    
    async def start_listening(self) -> None:
        """Start listening for voice input"""
        self._is_running = True
        await self.audio_pipeline.start_recording()
        print("🎤 Listening... (speak now)")
    
    async def stop_listening(self) -> None:
        """Stop listening for voice input"""
        self._is_running = False
        await self.audio_pipeline.stop_recording()
        print("🔇 Stopped listening")
    
    async def capture_speech(self) -> bytes:
        """
        Capture speech until silence is detected.
        
        Returns:
            Audio data of the speech segment
        """
        print("🎙️  Capturing speech...")
        
        audio_chunks = []
        speech_detected = False
        silence_start = None
        
        async for chunk in self.audio_pipeline.audio_generator(self.config.chunk_duration):
            if not self._is_running:
                break
            
            # Check for voice activity
            has_voice = await self.vad.process_audio_chunk(chunk)
            
            if has_voice:
                speech_detected = True
                silence_start = None
                audio_chunks.append(chunk)
            elif speech_detected:
                # Speech was detected, now silent
                if silence_start is None:
                    silence_start = asyncio.get_event_loop().time()
                
                # Check if silence duration exceeded
                if asyncio.get_event_loop().time() - silence_start >= self.config.silence_duration:
                    print("✓ Speech captured")
                    break
            
            # Safety timeout
            if len(audio_chunks) > 0 and len(audio_chunks) * self.config.chunk_duration > self.config.max_recording_duration:
                print("⚠ Max recording duration reached")
                break
        
        # Combine audio chunks
        if audio_chunks:
            audio_data = np.concatenate(audio_chunks)
            return audio_data.tobytes()
        
        return b""
    
    async def transcribe_audio(self, audio_data: bytes) -> str:
        """
        Transcribe audio using the engine.
        
        Args:
            audio_data: Raw audio bytes
            
        Returns:
            Transcribed text
        """
        if isinstance(self._current_engine, GeminiLiveEngine):
            # Use Gemini Live for transcription
            async with self._current_engine as session:
                self._session = session
                
                # Send audio
                await self._current_engine.send_audio(audio_data)
                
                # Receive transcription
                transcription = ""
                async for response in self._current_engine.receive_responses():
                    if response.get("text"):
                        transcription += response["text"]
                
                return transcription
        else:
            # Fallback to simple transcription (placeholder)
            return "Speech transcription not available for this engine"
    
    async def process_command(self, text: str) -> str:
        """
        Process user command with tool calling.
        
        Args:
            text: User's command text
            
        Returns:
            Response from the assistant
        """
        print(f"📝 Processing: {text}")
        
        # Check for shutdown phrase
        if self.config.shutdown_phrase.lower() in text.lower():
            return "SHUTDOWN"
        
        # Add to conversation history
        add_message("user", text)
        
        # Generate response using engine
        try:
            if isinstance(self._current_engine, GeminiLiveEngine):
                # Use Gemini Live for processing
                async with self._current_engine as session:
                    self._session = session
                    
                    # Build system prompt with memory
                    system_prompt = self._build_system_prompt()
                    
                    # Send text with system prompt
                    await self._current_engine.send_text(text, system_prompt=system_prompt)
                    
                    # Receive response
                    response_text = ""
                    tool_calls = []
                    
                    async for response in self._current_engine.receive_responses():
                        if response.get("text"):
                            response_text += response["text"]
                        if response.get("tool_calls"):
                            tool_calls.extend(response["tool_calls"])
                    
                    # Execute tool calls if any
                    if tool_calls:
                        print(f"🔧 Executing {len(tool_calls)} tool call(s)...")
                        tool_results = await self._execute_tools(tool_calls)
                        
                        # Send tool results back to engine
                        if tool_results:
                            await self._current_engine.send_text(
                                f"Tool results: {json.dumps(tool_results)}"
                            )
                            
                            # Get final response
                            response_text = ""
                            async for response in self._current_engine.receive_responses():
                                if response.get("text"):
                                    response_text += response["text"]
                    
                    # Add assistant response to history
                    add_message("assistant", response_text, tool_calls=tool_calls)
                    
                    return response_text
            else:
                # Fallback for other engines
                system_prompt = self._build_system_prompt()
                response = await self._current_engine.generate(text, system_prompt=system_prompt)
                add_message("assistant", response)
                return response
                
        except Exception as e:
            error_msg = f"Error processing command: {e}"
            print(f"❌ {error_msg}")
            return error_msg
    
    async def _execute_tools(self, tool_calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Execute tool calls"""
        results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            try:
                result = await self.tool_registry.execute_tool(tool_name, **tool_args)
                results.append({
                    "tool": tool_name,
                    "result": result,
                    "success": True
                })
            except Exception as e:
                results.append({
                    "tool": tool_name,
                    "result": str(e),
                    "success": False
                })
        
        return results
    
    async def speak_response(self, text: str) -> None:
        """Speak the response using text-to-speech (placeholder)"""
        print(f"🔊 Response: {text}")
        
        # TODO: Integrate TTS (Phase 4)
        # For now, just print the response
        pass
    
    async def run_conversation_loop(self) -> None:
        """Run the main conversation loop"""
        print("\n" + "="*50)
        print("🤖 Voice Assistant Active")
        print("="*50)
        print("📝 Instructions:")
        print("  - Speak naturally to interact")
        print(f"  - Say '{self.config.shutdown_phrase}' to stop")
        print("  - Press Ctrl+C to exit")
        print("="*50 + "\n")
        
        try:
            while self._is_running:
                # Start listening
                await self.start_listening()
                
                # Capture speech
                audio_data = await self.capture_speech()
                
                # Stop listening
                await self.stop_listening()
                
                if audio_data:
                    # Transcribe
                    transcription = await self.transcribe_audio(audio_data)
                    
                    if transcription and transcription.strip():
                        # Process command
                        response = await self.process_command(transcription)
                        
                        # Check for shutdown
                        if response == "SHUTDOWN":
                            print("👋 Shutting down...")
                            break
                        
                        # Speak response
                        await self.speak_response(response)
                        
                        print("\n" + "-"*50 + "\n")
                
                # Small delay before next round
                await asyncio.sleep(0.5)
                
        except KeyboardInterrupt:
            print("\n👋 Voice Assistant stopped by user")
        except Exception as e:
            print(f"\n❌ Error in conversation loop: {e}")
        finally:
            await self.shutdown()
    
    async def shutdown(self) -> None:
        """Shutdown the voice assistant"""
        self._is_running = False
        await self.stop_listening()
        
        # Save conversation history
        try:
            save_conversation()
            print("✓ Conversation history saved")
        except Exception as e:
            print(f"⚠ Failed to save conversation: {e}")
        
        if self._session:
            await self._current_engine.close()
        
        print("✓ Voice Assistant shutdown complete")
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.shutdown()


async def main():
    """Main entry point for voice assistant"""
    assistant = VoiceAssistant()
    
    async with assistant:
        await assistant.run_conversation_loop()


if __name__ == "__main__":
    asyncio.run(main())
