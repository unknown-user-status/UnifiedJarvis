"""
Anthropic Engine for UnifiedJarvis

Provides Anthropic Claude API integration, compatible with the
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
class AnthropicConfig:
    """Configuration specific to Anthropic engine"""
    api_key: Optional[str] = None
    model: str = "claude-sonnet-4-20250514"
    temperature: float = 0.7
    max_tokens: int = 2048
    base_url: str = "https://api.anthropic.com"
    timeout: float = 30.0


class AnthropicEngine:
    """
    Anthropic engine for cloud inference.
    
    Provides Anthropic Claude model access, compatible with
    OpenJarvis's engine interface.
    """
    
    def __init__(self, config: Optional[AnthropicConfig] = None):
        if not HTTPX_AVAILABLE:
            raise ImportError(
                "httpx package is required for Anthropic engine. "
                "Install with: pip install httpx"
            )
        
        self.config = config or AnthropicConfig()
        self._client: Optional[httpx.AsyncClient] = None
        self._available = False
        
        # Load configuration from unified config
        unified_config = get_config()
        if unified_config.engine.anthropic_api_key:
            self.config.api_key = unified_config.engine.anthropic_api_key
    
    async def initialize(self) -> None:
        """Initialize the Anthropic client"""
        if not self.config.api_key:
            raise ValueError("Anthropic API key is required")
        
        self._client = httpx.AsyncClient(
            base_url=self.config.base_url,
            headers={
                "x-api-key": self.config.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            },
            timeout=self.config.timeout
        )
        
        # Test connection
        try:
            response = await self._client.post("/v1/messages", json={
                "model": self.config.model,
                "max_tokens": 10,
                "messages": [{"role": "user", "content": "test"}]
            })
            
            # We expect either success or authentication error (which means API is reachable)
            self._available = True
        except Exception:
            self._available = False
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate text response"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            raise RuntimeError("Anthropic API is not available")
        
        payload = {
            "model": kwargs.get("model", self.config.model),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
            "messages": [{"role": "user", "content": prompt}],
        }
        
        # Add system prompt if provided
        if system_prompt:
            payload["system"] = system_prompt
        
        # Add temperature if supported by model
        if "temperature" in kwargs:
            payload["temperature"] = kwargs["temperature"]
        
        try:
            response = await self._client.post("/v1/messages", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data["content"][0]["text"]
            else:
                error_text = response.text
                raise RuntimeError(f"Anthropic API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to generate with Anthropic: {e}")
    
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Chat completion with message history"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            raise RuntimeError("Anthropic API is not available")
        
        payload = {
            "model": kwargs.get("model", self.config.model),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
            "messages": messages,
        }
        
        # Add temperature if supported by model
        if "temperature" in kwargs:
            payload["temperature"] = kwargs["temperature"]
        
        try:
            response = await self._client.post("/v1/messages", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data["content"][0]["text"]
            else:
                error_text = response.text
                raise RuntimeError(f"Anthropic API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to chat with Anthropic: {e}")
    
    async def generate_stream(self, prompt: str) -> AsyncGenerator[str, None]:
        """Generate text response with streaming"""
        if not self._available:
            await self.initialize()
        
        if not self._available:
            raise RuntimeError("Anthropic API is not available")
        
        payload = {
            "model": self.config.model,
            "max_tokens": self.config.max_tokens,
            "messages": [{"role": "user", "content": prompt}],
            "stream": True,
        }
        
        try:
            async with self._client.stream("POST", "/v1/messages", json=payload) as response:
                if response.status_code == 200:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "event: message_stop":
                                break
                            try:
                                data = json.loads(data_str)
                                if "delta" in data and "text" in data["delta"]:
                                    yield data["delta"]["text"]
                            except json.JSONDecodeError:
                                continue
                else:
                    error_text = await response.aiohttp_response.text()
                    raise RuntimeError(f"Anthropic API error: {error_text}")
        except Exception as e:
            raise RuntimeError(f"Failed to generate stream with Anthropic: {e}")
    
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
        """Check if Anthropic is available"""
        return self._available and bool(self.config.api_key)
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get information about this engine"""
        return {
            "name": "anthropic",
            "type": "cloud",
            "description": "Anthropic Claude models via API",
            "model": self.config.model,
            "base_url": self.config.base_url,
            "capabilities": [
                "text_generation",
                "chat_completion",
                "streaming",
                "vision",
                "function_calling"
            ],
            "requires_api_key": True,
            "api_key_configured": bool(self.config.api_key),
            "available": self._available,
        }


# Factory function
def create_anthropic_engine(**kwargs) -> AnthropicEngine:
    """Factory function to create Anthropic engine instance"""
    config = AnthropicConfig(**kwargs)
    return AnthropicEngine(config)
