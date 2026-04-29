"""
Ollama Engine for UnifiedJarvis

Provides local inference using Ollama, integrated into the
OpenJarvis framework architecture.
"""

import asyncio
import aiohttp
from typing import Any, AsyncGenerator, Optional, Dict, List
from dataclasses import dataclass
import json

from ..config import get_config


@dataclass
class OllamaConfig:
    """Configuration specific to Ollama engine"""
    base_url: str = "http://localhost:11434"
    model: str = "qwen3:8b"
    temperature: float = 0.7
    top_p: float = 0.9
    max_tokens: int = 2048
    stream: bool = False


class OllamaEngine:
    """
    Ollama engine for local inference.
    
    Provides local LLM inference using Ollama, compatible with
    OpenJarvis's engine interface.
    """
    
    def __init__(self, config: Optional[OllamaConfig] = None):
        self.config = config or OllamaConfig()
        self._session: Optional[aiohttp.ClientSession] = None
        self._available = False
        
        # Load configuration from unified config
        unified_config = get_config()
        if unified_config.engine.ollama_base_url:
            self.config.base_url = unified_config.engine.ollama_base_url
        if unified_config.engine.ollama_model:
            self.config.model = unified_config.engine.ollama_model
    
    async def initialize(self) -> None:
        """Initialize the Ollama client"""
        self._session = aiohttp.ClientSession()
        
        # Check if Ollama is available
        try:
            async with self._session.get(f"{self.config.base_url}/api/tags") as response:
                if response.status == 200:
                    self._available = True
                else:
                    self._available = False
        except Exception:
            self._available = False
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate text response"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            raise RuntimeError("Ollama is not available. Make sure Ollama is running.")
        
        # Build messages with system prompt if provided
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "stream": self.config.stream,
            "options": {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "top_p": kwargs.get("top_p", self.config.top_p),
                "num_predict": kwargs.get("max_tokens", self.config.max_tokens),
            }
        }
        
        try:
            async with self._session.post(
                f"{self.config.base_url}/api/chat",
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("message", {}).get("content", "")
                else:
                    error_text = await response.text()
                    raise RuntimeError(f"Ollama API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to generate with Ollama: {e}")
    
    async def generate_stream(self, prompt: str) -> AsyncGenerator[str, None]:
        """Generate text response with streaming"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            raise RuntimeError("Ollama is not available")
        
        payload = {
            "model": self.config.model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "temperature": self.config.temperature,
                "top_p": self.config.top_p,
                "num_predict": self.config.max_tokens,
            }
        }
        
        try:
            async with self._session.post(
                f"{self.config.base_url}/api/generate",
                json=payload
            ) as response:
                if response.status == 200:
                    async for line in response.content:
                        if line:
                            try:
                                data = json.loads(line.decode('utf-8'))
                                if "response" in data:
                                    yield data["response"]
                            except json.JSONDecodeError:
                                continue
                else:
                    error_text = await response.text()
                    raise RuntimeError(f"Ollama API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to generate stream with Ollama: {e}")
    
    async def list_models(self) -> List[str]:
        """List available models in Ollama"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            return []
        
        try:
            async with self._session.get(f"{self.config.base_url}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    return [model["name"] for model in data.get("models", [])]
                else:
                    return []
        except Exception:
            return []
    
    async def pull_model(self, model: str) -> bool:
        """Pull a model from Ollama registry"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            return False
        
        try:
            async with self._session.post(
                f"{self.config.base_url}/api/pull",
                json={"name": model}
            ) as response:
                return response.status == 200
        except Exception:
            return False
    
    async def close(self) -> None:
        """Close the session"""
        if self._session:
            await self._session.close()
            self._session = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    def is_available(self) -> bool:
        """Check if Ollama is available"""
        return self._available
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get information about this engine"""
        return {
            "name": "ollama",
            "type": "local",
            "description": "Local inference using Ollama",
            "model": self.config.model,
            "base_url": self.config.base_url,
            "capabilities": [
                "text_generation",
                "streaming",
                "local_inference",
                "multiple_models"
            ],
            "requires_api_key": False,
            "api_key_configured": True,
            "available": self._available,
        }


class OllamaChatEngine:
    """
    Ollama engine with chat completion support.
    Provides conversation history management.
    """
    
    def __init__(self, config: Optional[OllamaConfig] = None):
        self.config = config or OllamaConfig()
        self._session: Optional[aiohttp.ClientSession] = None
        self._available = False
        self._conversation_history: List[Dict[str, str]] = []
        
        # Load configuration from unified config
        unified_config = get_config()
        if unified_config.engine.ollama_base_url:
            self.config.base_url = unified_config.engine.ollama_base_url
        if unified_config.engine.ollama_model:
            self.config.model = unified_config.engine.ollama_model
    
    async def initialize(self) -> None:
        """Initialize the Ollama client"""
        self._session = aiohttp.ClientSession()
        
        # Check if Ollama is available
        try:
            async with self._session.get(f"{self.config.base_url}/api/tags") as response:
                if response.status == 200:
                    self._available = True
                else:
                    self._available = False
        except Exception:
            self._available = False
    
    async def chat(self, message: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Send a chat message and get response"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            raise RuntimeError("Ollama is not available")
        
        # Build messages with system prompt if provided
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.extend(self._conversation_history)
        messages.append({"role": "user", "content": message})
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "top_p": kwargs.get("top_p", self.config.top_p),
                "num_predict": kwargs.get("max_tokens", self.config.max_tokens),
            }
        }
        
        try:
            async with self._session.post(
                f"{self.config.base_url}/api/chat",
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    response_text = data.get("message", {}).get("content", "")
                    
                    # Add user message to history
                    self._conversation_history.append({"role": "user", "content": message})
                    
                    # Add assistant response to history
                    self._conversation_history.append({
                        "role": "assistant",
                        "content": response_text
                    })
                    
                    return response_text
                else:
                    error_text = await response.text()
                    raise RuntimeError(f"Ollama API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to chat with Ollama: {e}")
    
    def clear_history(self) -> None:
        """Clear conversation history"""
        self._conversation_history = []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self._conversation_history.copy()
    
    async def close(self) -> None:
        """Close the session"""
        if self._session:
            await self._session.close()
            self._session = None
    
    def is_available(self) -> bool:
        """Check if Ollama is available"""
        return self._available
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get information about this engine"""
        return {
            "name": "ollama_chat",
            "type": "local",
            "description": "Local chat completion using Ollama",
            "model": self.config.model,
            "base_url": self.config.base_url,
            "capabilities": [
                "chat_completion",
                "conversation_history",
                "streaming",
                "local_inference"
            ],
            "requires_api_key": False,
            "api_key_configured": True,
            "available": self._available,
        }


# Factory function
def create_ollama_engine(engine_type: str = "generate", **kwargs) -> Any:
    """
    Factory function to create Ollama engine instances.
    
    Args:
        engine_type: Type of engine ("generate" or "chat")
        **kwargs: Configuration parameters
        
    Returns:
        Ollama engine instance
    """
    config = OllamaConfig(**kwargs)
    
    if engine_type == "generate":
        return OllamaEngine(config)
    elif engine_type == "chat":
        return OllamaChatEngine(config)
    else:
        raise ValueError(f"Unknown Ollama engine type: {engine_type}")
