"""
Engine Manager for UnifiedJarvis

Manages multiple inference engines (Gemini Live, Ollama, OpenAI, Anthropic)
with automatic selection, fallback, and load balancing.
"""

import asyncio
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
from enum import Enum
import json

from . import GeminiLiveEngine, GeminiLiveTextEngine, GeminiLiveConfig
from .ollama import OllamaEngine, OllamaChatEngine, create_ollama_engine
from .openai import OpenAIEngine, create_openai_engine
from .anthropic import AnthropicEngine, create_anthropic_engine
from ..config import get_config


class EngineType(Enum):
    """Supported engine types"""
    GEMINI_LIVE = "gemini_live"
    GEMINI_LIVE_TEXT = "gemini_live_text"
    OLLAMA = "ollama"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


@dataclass
class EngineStatus:
    """Status of an engine"""
    name: str
    available: bool
    healthy: bool
    last_check: float
    error_message: Optional[str] = None
    latency_ms: Optional[float] = None


class EngineManager:
    """
    Manages multiple inference engines with automatic selection and fallback.
    
    Provides unified interface for different engines while handling
    availability checks, health monitoring, and automatic failover.
    """
    
    def __init__(self):
        self._engines: Dict[str, Any] = {}
        self._engine_configs: Dict[str, Any] = {}
        self._engine_status: Dict[str, EngineStatus] = {}
        self._primary_engine: Optional[str] = None
        self._fallback_chain: List[str] = []
        
        # Load configuration
        self.config = get_config()
        
        # Initialize engines
        self._initialize_engines()
    
    def _initialize_engines(self) -> None:
        """Initialize all configured engines"""
        # Initialize Gemini Live (always available if configured)
        self._init_gemini_live()
        
        # Initialize other engines based on configuration
        self._init_ollama()
        self._init_openai()
        self._init_anthropic()
        
        # Set primary engine and fallback chain
        self._setup_engine_selection()
    
    def _init_gemini_live(self) -> None:
        """Initialize Gemini Live engine"""
        try:
            gemini_config = GeminiLiveConfig(
                api_key=self.config.engine.gemini_api_key,
                model=self.config.engine.gemini_model
            )
            
            # Create text config with text model
            gemini_text_config = GeminiLiveConfig(
                api_key=self.config.engine.gemini_api_key,
                model=self.config.engine.gemini_text_model
            )
            
            # Create both live and text variants
            live_engine = GeminiLiveEngine(gemini_config)
            text_engine = GeminiLiveTextEngine(gemini_text_config)
            
            self._engines[EngineType.GEMINI_LIVE.value] = live_engine
            self._engines[EngineType.GEMINI_LIVE_TEXT.value] = text_engine
            self._engine_configs[EngineType.GEMINI_LIVE.value] = gemini_config
            
            # Check availability for both engines
            self._engine_status[EngineType.GEMINI_LIVE.value] = EngineStatus(
                name=EngineType.GEMINI_LIVE.value,
                available=live_engine.is_available(),
                healthy=True,
                last_check=0
            )
            
            self._engine_status[EngineType.GEMINI_LIVE_TEXT.value] = EngineStatus(
                name=EngineType.GEMINI_LIVE_TEXT.value,
                available=text_engine.is_available(),
                healthy=True,
                last_check=0
            )
            
        except Exception as e:
            self._engine_status[EngineType.GEMINI_LIVE.value] = EngineStatus(
                name=EngineType.GEMINI_LIVE.value,
                available=False,
                healthy=False,
                last_check=0,
                error_message=str(e)
            )
            self._engine_status[EngineType.GEMINI_LIVE_TEXT.value] = EngineStatus(
                name=EngineType.GEMINI_LIVE_TEXT.value,
                available=False,
                healthy=False,
                last_check=0,
                error_message=str(e)
            )
    
    def _init_ollama(self) -> None:
        """Initialize Ollama engine"""
        try:
            ollama_engine = create_ollama_engine()
            self._engines[EngineType.OLLAMA.value] = ollama_engine
            self._engine_status[EngineType.OLLAMA.value] = EngineStatus(
                name=EngineType.OLLAMA.value,
                available=ollama_engine.is_available(),
                healthy=True,
                last_check=0
            )
        except Exception as e:
            self._engine_status[EngineType.OLLAMA.value] = EngineStatus(
                name=EngineType.OLLAMA.value,
                available=False,
                healthy=False,
                last_check=0,
                error_message=str(e)
            )
    
    def _init_openai(self) -> None:
        """Initialize OpenAI engine"""
        try:
            openai_engine = create_openai_engine()
            self._engines[EngineType.OPENAI.value] = openai_engine
            self._engine_status[EngineType.OPENAI.value] = EngineStatus(
                name=EngineType.OPENAI.value,
                available=openai_engine.is_available(),
                healthy=True,
                last_check=0
            )
        except Exception as e:
            self._engine_status[EngineType.OPENAI.value] = EngineStatus(
                name=EngineType.OPENAI.value,
                available=False,
                healthy=False,
                last_check=0,
                error_message=str(e)
            )
    
    def _init_anthropic(self) -> None:
        """Initialize Anthropic engine"""
        try:
            anthropic_engine = create_anthropic_engine()
            self._engines[EngineType.ANTHROPIC.value] = anthropic_engine
            self._engine_status[EngineType.ANTHROPIC.value] = EngineStatus(
                name=EngineType.ANTHROPIC.value,
                available=anthropic_engine.is_available(),
                healthy=True,
                last_check=0
            )
        except Exception as e:
            self._engine_status[EngineType.ANTHROPIC.value] = EngineStatus(
                name=EngineType.ANTHROPIC.value,
                available=False,
                healthy=False,
                last_check=0,
                error_message=str(e)
            )
    
    def _setup_engine_selection(self) -> None:
        """Setup primary engine and fallback chain"""
        # Set primary engine from config
        primary = self.config.engine.primary_engine
        if primary in self._engines:
            self._primary_engine = primary
        else:
            # Fallback to first available engine
            for engine_name, engine in self._engines.items():
                if self._engine_status[engine_name].available:
                    self._primary_engine = engine_name
                    break
        
        # Setup fallback chain (priority order)
        self._fallback_chain = [
            EngineType.GEMINI_LIVE.value,
            EngineType.GEMINI_LIVE_TEXT.value,
            EngineType.OLLAMA.value,
            EngineType.OPENAI.value,
            EngineType.ANTHROPIC.value,
        ]
        
        # Filter to only available engines
        self._fallback_chain = [
            engine for engine in self._fallback_chain
            if self._engine_status.get(engine, EngineStatus(
                name=engine, available=False, healthy=False, last_check=0
            )).available
        ]
    
    def get_engine(self, engine_name: Optional[str] = None) -> Any:
        """
        Get an engine by name, using automatic selection if not specified.
        
        Args:
            engine_name: Specific engine to use, or None for automatic selection
            
        Returns:
            Engine instance
            
        Raises:
            ValueError: If no suitable engine is available
        """
        if engine_name:
            if engine_name not in self._engines:
                raise ValueError(f"Engine not found: {engine_name}")
            if not self._engine_status[engine_name].available:
                raise ValueError(f"Engine not available: {engine_name}")
            return self._engines[engine_name]
        
        # Automatic selection with fallback
        if self._primary_engine and self._engine_status[self._primary_engine].available:
            return self._engines[self._primary_engine]
        
        # Try fallback chain
        for engine_name in self._fallback_chain:
            if self._engine_status[engine_name].available:
                return self._engines[engine_name]
        
        raise ValueError("No available engines found")
    
    async def check_engine_health(self, engine_name: str) -> EngineStatus:
        """
        Check the health of a specific engine.
        
        Args:
            engine_name: Name of the engine to check
            
        Returns:
            EngineStatus with current health information
        """
        import time
        
        if engine_name not in self._engines:
            return EngineStatus(
                name=engine_name,
                available=False,
                healthy=False,
                last_check=time.time(),
                error_message="Engine not found"
            )
        
        try:
            engine = self._engines[engine_name]
            
            # Basic health check - try to get engine info
            if hasattr(engine, 'get_engine_info'):
                info = engine.get_engine_info()
                available = info.get('api_key_configured', False)
                
                return EngineStatus(
                    name=engine_name,
                    available=available,
                    healthy=available,
                    last_check=time.time()
                )
            elif hasattr(engine, 'is_available'):
                available = engine.is_available()
                
                return EngineStatus(
                    name=engine_name,
                    available=available,
                    healthy=available,
                    last_check=time.time()
                )
            else:
                return EngineStatus(
                    name=engine_name,
                    available=True,
                    healthy=True,
                    last_check=time.time()
                )
                
        except Exception as e:
            return EngineStatus(
                name=engine_name,
                available=False,
                healthy=False,
                last_check=time.time(),
                error_message=str(e)
            )
    
    async def check_all_engines(self) -> Dict[str, EngineStatus]:
        """Check health of all engines"""
        for engine_name in self._engines:
            self._engine_status[engine_name] = await self.check_engine_health(engine_name)
        
        # Rebuild fallback chain based on current availability
        self._setup_engine_selection()
        
        return self._engine_status
    
    def list_available_engines(self) -> List[str]:
        """List all available engines"""
        return [
            name for name, status in self._engine_status.items()
            if status.available
        ]
    
    def list_all_engines(self) -> List[str]:
        """List all configured engines (available or not)"""
        return list(self._engines.keys())
    
    def get_engine_info(self, engine_name: str) -> Dict[str, Any]:
        """Get detailed information about an engine"""
        if engine_name not in self._engines:
            return {"error": "Engine not found"}
        
        engine = self._engines[engine_name]
        status = self._engine_status.get(engine_name)
        
        info = {
            "name": engine_name,
            "available": status.available if status else False,
            "healthy": status.healthy if status else False,
            "error": status.error_message if status else None,
        }
        
        # Add engine-specific info
        if hasattr(engine, 'get_engine_info'):
            try:
                engine_info = engine.get_engine_info()
                info.update(engine_info)
            except Exception:
                pass
        
        return info
    
    def set_primary_engine(self, engine_name: str) -> None:
        """Set the primary engine"""
        if engine_name not in self._engines:
            raise ValueError(f"Engine not found: {engine_name}")
        
        if not self._engine_status[engine_name].available:
            raise ValueError(f"Engine not available: {engine_name}")
        
        self._primary_engine = engine_name
        self.config.engine.primary_engine = engine_name
        self.config.save()
    
    async def generate(
        self, 
        prompt: str, 
        engine_name: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Generate text using the best available engine.
        
        Args:
            prompt: Text prompt to generate from
            engine_name: Specific engine to use, or None for automatic selection
            **kwargs: Additional parameters for generation
            
        Returns:
            Generated text response
        """
        engine = self.get_engine(engine_name)
        
        if hasattr(engine, 'generate'):
            return await engine.generate(prompt, **kwargs)
        else:
            # Fallback for engines that don't have generate method
            raise NotImplementedError(f"Engine {engine_name} doesn't support text generation")


# Global engine manager instance
_manager: Optional[EngineManager] = None

def get_engine_manager() -> EngineManager:
    """Get global engine manager instance"""
    global _manager
    if _manager is None:
        _manager = EngineManager()
    return _manager

def reload_engines() -> EngineManager:
    """Reload all engines (useful after config changes)"""
    global _manager
    _manager = None
    return get_engine_manager()
