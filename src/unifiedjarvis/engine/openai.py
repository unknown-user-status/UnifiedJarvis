"""
OpenAI Engine for UnifiedJarvis

Provides OpenAI API integration, compatible with the
OpenJarvis framework architecture.
"""

import asyncio
from typing import Any, AsyncGenerator, Optional, Dict, List
from dataclasses import dataclass
import json

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False

from ..config import get_config


@dataclass
class OpenAIConfig:
    """Configuration specific to OpenAI engine"""
    api_key: Optional[str] = None
    model: str = "gpt-4o"
    temperature: float = 0.7
    max_tokens: int = 2048
    base_url: str = "https://api.openai.com/v1"
    timeout: float = 30.0


class OpenAIEngine:
    """
    OpenAI engine for cloud inference.
    
    Provides OpenAI GPT model access, compatible with
    OpenJarvis's engine interface.
    """
    
    def __init__(self, config: Optional[OpenAIConfig] = None):
        if not HTTPX_AVAILABLE:
            raise ImportError(
                "httpx package is required for OpenAI engine. "
                "Install with: pip install httpx"
            )
        
        self.config = config or OpenAIConfig()
        self._client: Optional[httpx.AsyncClient] = None
        self._available = False
        
        # Load configuration from unified config
        unified_config = get_config()
        if unified_config.engine.openai_api_key:
            self.config.api_key = unified_config.engine.openai_api_key
    
    async def initialize(self) -> None:
        """Initialize the OpenAI client"""
        if not self.config.api_key:
            raise ValueError("OpenAI API key is required")
        
        self._client = httpx.AsyncClient(
            base_url=self.config.base_url,
            headers={"Authorization": f"Bearer {self.config.api_key}"},
            timeout=self.config.timeout
        )
        
        # Test connection
        try:
            response = await self._client.get("/models")
            if response.status_code == 200:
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
            raise RuntimeError("OpenAI API is not available")
        
        # Build messages with system prompt if provided
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": kwargs.get("model", self.config.model),
            "messages": messages,
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
        }
        
        try:
            response = await self._client.post("/chat/completions", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
            else:
                error_text = response.text
                raise RuntimeError(f"OpenAI API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to generate with OpenAI: {e}")
    
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Chat completion with message history"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            raise RuntimeError("OpenAI API is not available")
        
        payload = {
            "model": kwargs.get("model", self.config.model),
            "messages": messages,
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
        }
        
        try:
            response = await self._client.post("/chat/completions", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
            else:
                error_text = response.text
                raise RuntimeError(f"OpenAI API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to chat with OpenAI: {e}")
    
    async def generate_stream(self, prompt: str) -> AsyncGenerator[str, None]:
        """Generate text response with streaming"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            raise RuntimeError("OpenAI API is not available")
        
        payload = {
            "model": self.config.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "stream": True,
        }
        
        try:
            async with self._client.stream("POST", "/chat/completions", json=payload) as response:
                if response.status_code == 200:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "[DONE]":
                                break
                            try:
                                data = json.loads(data_str)
                                if "choices" in data and len(data["choices"]) > 0:
                                    delta = data["choices"][0].get("delta", {})
                                    if "content" in delta:
                                        yield delta["content"]
                            except json.JSONDecodeError:
                                continue
                else:
                    error_text = await response.aiohttp_response.text()
                    raise RuntimeError(f"OpenAI API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to generate stream with OpenAI: {e}")
    
    async def list_models(self) -> List[str]:
        """List available models"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            return []
        
        try:
            response = await self._client.get("/models")
            if response.status_code == 200:
                data = response.json()
                return [model["id"] for model in data.get("data", [])]
            else:
                return []
        except Exception:
            return []
    
    async def close(self) -> None:
        """Close the client"""
        if self._client:
            await self._client.aclose()
            self._client = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    def is_available(self) -> bool:
        """Check if OpenAI is available"""
        return self._available and bool(self.config.api_key)
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get information about this engine"""
        return {
            "name": "openai",
            "type": "cloud",
            "description": "OpenAI GPT models via API",
            "model": self.config.model,
            "base_url": self.config.base_url,
            "capabilities": [
                "text_generation",
                "chat_completion",
                "streaming",
                "function_calling",
                "multiple_models"
            ],
            "requires_api_key": True,
            "api_key_configured": bool(self.config.api_key),
            "available": self._available,
        }


# Factory function
def create_openai_engine(**kwargs) -> OpenAIEngine:
    """Factory function to create OpenAI engine instance"""
    config = OpenAIConfig(**kwargs)
    return OpenAIEngine(config)
