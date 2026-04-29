"""
Gemini Live Engine for UnifiedJarvis

Ports Jarvis-MK37's Gemini Live API integration as a pluggable engine
in the OpenJarvis framework architecture.
"""

import asyncio
from typing import Any, AsyncGenerator, Optional, Dict, List
from dataclasses import dataclass
import json

try:
    from google import genai
    from google.genai import types
    GOOGLE_GENAI_AVAILABLE = True
except ImportError:
    GOOGLE_GENAI_AVAILABLE = False

from ..config import get_config


@dataclass
class GeminiLiveConfig:
    """Configuration specific to Gemini Live engine"""
    model: str = "models/gemini-2.5-flash-native-audio-preview-12-2025"
    api_key: Optional[str] = None
    generation_config: Optional[Dict] = None
    
    def __post_init__(self):
        if self.generation_config is None:
            self.generation_config = {
                "response_modalities": ["AUDIO", "TEXT"],
                "speech_config": {
                    "voice_config": {
                        "prebuilt_voice_config": {"voice_name": "Aoede"}
                    }
                }
            }


class GeminiLiveEngine:
    """
    Gemini Live API engine integrated into OpenJarvis framework.
    
    This engine provides ultra-low latency voice interaction using
    Google's Gemini Live API, originally from Jarvis-MK37.
    """
    
    def __init__(self, config: Optional[GeminiLiveConfig] = None):
        if not GOOGLE_GENAI_AVAILABLE:
            raise ImportError(
                "google-genai package is required for Gemini Live engine. "
                "Install with: pip install google-genai"
            )
        
        self.config = config or GeminiLiveConfig()
        self.client: Optional[genai.Client] = None
        self.session: Optional[Any] = None
        self._connected = False
        
        # Load API key from unified config
        unified_config = get_config()
        if not self.config.api_key:
            self.config.api_key = unified_config.get_gemini_api_key()
    
    async def initialize(self) -> None:
        """Initialize the Gemini Live client"""
        if not self.config.api_key:
            raise ValueError("Gemini API key is required")
        
        self.client = genai.Client(
            api_key=self.config.api_key,
            http_options={"api_version": "v1alpha"}
        )
        self._connected = True
    
    async def connect(self) -> Any:
        """Establish live session with Gemini API"""
        if not self._connected:
            await self.initialize()
        
        config = types.LiveConnectConfig(
            response_modalities=self.config.generation_config["response_modalities"],
            generation_config=types.GenerationConfig(
                **self.config.generation_config
            )
        )
        
        self.session = await self.client.aio.live.connect(
            model=self.config.model,
            config=config
        )
        
        return self.session
    
    async def send_audio(self, audio_data: bytes) -> None:
        """Send audio data to the live session"""
        if not self.session:
            raise RuntimeError("Session not connected. Call connect() first.")
        
        await self.session.send(
            types.LiveClientMessage(
                realtime_input=types.RealtimeInput(
                    media_chunks=[types.Blob(data=audio_data, mime_type="audio/raw")]
                )
            )
        )
    
    async def send_text(self, text: str, system_prompt: Optional[str] = None) -> None:
        """Send text message to the live session"""
        if not self.session:
            raise RuntimeError("Session not connected. Call connect() first.")
        
        # If system prompt is provided, prepend it
        if system_prompt:
            text = f"{system_prompt}\n\nUser: {text}"
        
        await self.session.send(
            types.LiveClientMessage(
                text=text
            )
        )
    
    async def receive_responses(self) -> AsyncGenerator[Dict[str, Any], None]:
        """Receive responses from the live session"""
        if not self.session:
            raise RuntimeError("Session not connected. Call connect() first.")
        
        async for response in self.session.receive():
            response_data = {
                "text": None,
                "audio": None,
                "thought": None,
                "tool_calls": None,
            }
            
            # Extract text response
            if hasattr(response, 'text') and response.text:
                response_data["text"] = response.text
            
            # Extract audio data
            if hasattr(response, 'data') and response.data:
                for part in response.data:
                    if hasattr(part, 'text') and part.text:
                        if response_data["text"] is None:
                            response_data["text"] = part.text
                        else:
                            response_data["text"] += part.text
                    
                    if hasattr(part, 'inline_data') and part.inline_data:
                        response_data["audio"] = part.inline_data.data
            
            # Extract tool calls
            if hasattr(response, 'tool_calls') and response.tool_calls:
                response_data["tool_calls"] = [
                    {
                        "name": call.function_call.name,
                        "args": json.loads(call.function_call.args)
                    }
                    for call in response.tool_calls
                ]
            
            yield response_data
    
    async def close(self) -> None:
        """Close the live session"""
        if self.session:
            await self.session.close()
            self.session = None
        self._connected = False
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    def is_available(self) -> bool:
        """Check if the engine is available"""
        return GOOGLE_GENAI_AVAILABLE and bool(self.config.api_key)
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get information about this engine"""
        return {
            "name": "gemini_live",
            "type": "cloud",
            "description": "Google Gemini Live API with ultra-low latency voice",
            "model": self.config.model,
            "capabilities": [
                "realtime_voice",
                "text_generation",
                "tool_calling",
                "multimodal"
            ],
            "requires_api_key": True,
            "api_key_configured": bool(self.config.api_key),
        }


class GeminiLiveTextEngine:
    """
    Text-only version of Gemini engine for non-voice use cases.
    Provides compatibility with OpenJarvis's standard engine interface.
    """
    
    def __init__(self, config: Optional[GeminiLiveConfig] = None):
        if not GOOGLE_GENAI_AVAILABLE:
            raise ImportError("google-genai package is required")
        
        self.config = config or GeminiLiveConfig()
        self.client: Optional[genai.Client] = None
        
        # Load API key from unified config
        unified_config = get_config()
        if not self.config.api_key:
            self.config.api_key = unified_config.get_gemini_api_key()
    
    def initialize(self) -> None:
        """Initialize the Gemini client"""
        if not self.config.api_key:
            raise ValueError("Gemini API key is required")
        
        self.client = genai.Client(
            api_key=self.config.api_key,
            http_options={"api_version": "v1alpha"}
        )
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate text response"""
        if not self.client:
            self.initialize()
        
        # If system prompt is provided, prepend it
        if system_prompt:
            prompt = f"{system_prompt}\n\nUser: {prompt}"
        
        response = await self.client.aio.models.generate_content(
            model=self.config.model,
            contents=prompt,
            **kwargs
        )
        
        return response.text
    
    def is_available(self) -> bool:
        """Check if the engine is available"""
        return GOOGLE_GENAI_AVAILABLE and bool(self.config.api_key)
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get information about this engine"""
        return {
            "name": "gemini_live_text",
            "type": "cloud",
            "description": "Google Gemini API (text-only)",
            "model": self.config.model,
            "capabilities": [
                "text_generation",
                "tool_calling"
            ],
            "requires_api_key": True,
            "api_key_configured": bool(self.config.api_key),
        }


# Engine factory function for OpenJarvis compatibility
def create_engine(engine_type: str = "live", **kwargs) -> Any:
    """
    Factory function to create Gemini Live engine instances.
    Compatible with OpenJarvis's engine creation pattern.
    """
    config = GeminiLiveConfig(**kwargs)
    
    if engine_type == "live":
        return GeminiLiveEngine(config)
    elif engine_type == "text":
        return GeminiLiveTextEngine(config)
    else:
        raise ValueError(f"Unknown engine type: {engine_type}")


# Import engine manager for unified interface
from .manager import EngineManager, get_engine_manager, reload_engines, EngineType

__all__ = [
    "GeminiLiveEngine",
    "GeminiLiveTextEngine", 
    "GeminiLiveConfig",
    "create_engine",
    "EngineManager",
    "get_engine_manager",
    "reload_engines",
    "EngineType",
]
