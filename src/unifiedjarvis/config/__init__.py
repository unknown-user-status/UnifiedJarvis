"""
Unified Configuration System for UnifiedJarvis

Handles configuration for both OpenJarvis framework components
and Jarvis-MK37 voice capabilities.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field


@dataclass
class EngineConfig:
    """Configuration for inference engines"""
    primary_engine: str = "gemini_live"  # Default to Jarvis-MK37's Gemini Live
    fallback_engine: str = "ollama"
    
    # Gemini Live specific (Jarvis-MK37)
    gemini_api_key: Optional[str] = None
    gemini_model: str = "models/gemini-2.5-flash-native-audio-preview-12-2025"
    gemini_text_model: str = "gemini-1.5-flash"  # Text-only model
    
    # Ollama specific (OpenJarvis)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:8b"
    
    # Cloud engines (OpenJarvis)
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None


@dataclass 
class VoiceConfig:
    """Configuration for voice capabilities (Jarvis-MK37)"""
    enabled: bool = True
    sample_rate: int = 16000
    channels: int = 1
    chunk_size: int = 1024
    energy_threshold: float = 0.018
    silence_duration: float = 1.2  # seconds
    standby_mode: bool = True  # Always listening
    
    # Audio devices
    input_device: Optional[str] = None
    output_device: Optional[str] = None


@dataclass
class MemoryConfig:
    """Configuration for memory systems (OpenJarvis)"""
    enabled: bool = True
    backend: str = "faiss"  # faiss, colbert, bm25, simple
    vector_dimension: int = 768
    max_memory_entries: int = 10000
    storage_path: Optional[str] = None  # Defaults to ~/.unifiedjarvis/memory
    
    # FAISS specific
    faiss_index_type: str = "flat"
    
    # Simple memory (Jarvis-MK37 fallback)
    simple_memory_file: str = "memory.json"


@dataclass
class ToolConfig:
    """Configuration for tools/actions"""
    enabled_tools: list = field(default_factory=lambda: [
        "browser_control",
        "computer_control", 
        "file_controller",
        "screen_processor",
        "web_search",
        "code_execution",
    ])
    
    # Jarvis-MK37 specific actions
    jarvis_actions_enabled: bool = True
    actions_directory: str = "actions"


@dataclass
class UIConfig:
    """Configuration for user interfaces"""
    primary_interface: str = "voice"  # voice, web, cli
    web_ui_enabled: bool = True
    web_ui_port: int = 8000
    voice_ui_enabled: bool = True
    cli_enabled: bool = True


@dataclass
class SystemConfig:
    """System-level configuration"""
    os_system: str = "windows"  # auto-detected
    debug_mode: bool = False
    log_level: str = "INFO"
    data_directory: str = "data"
    cache_directory: str = "cache"


class UnifiedConfig:
    """
    Unified configuration manager that handles both OpenJarvis and Jarvis-MK37
    configuration needs in a single system.
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or Path("config/unified_config.json")
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Configuration sections
        self.engine = EngineConfig()
        self.voice = VoiceConfig()
        self.memory = MemoryConfig()
        self.tools = ToolConfig()
        self.ui = UIConfig()
        self.system = SystemConfig()
        
        # Load existing config if available
        self.load()
    
    def load(self) -> None:
        """Load configuration from file"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    data = json.load(f)
                
                # Load each section
                if 'engine' in data:
                    self.engine = EngineConfig(**data['engine'])
                if 'voice' in data:
                    self.voice = VoiceConfig(**data['voice'])
                if 'memory' in data:
                    self.memory = MemoryConfig(**data['memory'])
                if 'tools' in data:
                    self.tools = ToolConfig(**data['tools'])
                if 'ui' in data:
                    self.ui = UIConfig(**data['ui'])
                if 'system' in data:
                    self.system = SystemConfig(**data['system'])
                    
            except Exception as e:
                print(f"Warning: Could not load config: {e}")
                self._create_default_config()
        else:
            self._create_default_config()
    
    def save(self) -> None:
        """Save configuration to file"""
        config_data = {
            'engine': self.engine.__dict__,
            'voice': self.voice.__dict__,
            'memory': self.memory.__dict__,
            'tools': self.tools.__dict__,
            'ui': self.ui.__dict__,
            'system': self.system.__dict__,
        }
        
        with open(self.config_path, 'w') as f:
            json.dump(config_data, f, indent=2)
    
    def _create_default_config(self) -> None:
        """Create default configuration"""
        # Auto-detect OS
        import platform
        self.system.os_system = platform.system().lower()
        
        # Load API keys from environment if available
        self.engine.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.engine.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.engine.anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')
        
        # Try to load from Jarvis-MK37 config if it exists
        jarvis_config_path = Path("../Jarvis-MK37/config/api_keys.json")
        if jarvis_config_path.exists():
            try:
                with open(jarvis_config_path, 'r') as f:
                    jarvis_config = json.load(f)
                    if 'gemini_api_key' in jarvis_config:
                        self.engine.gemini_api_key = jarvis_config['gemini_api_key']
            except Exception:
                pass
        
        self.save()
    
    def get_gemini_api_key(self) -> str:
        """Get Gemini API key with fallback"""
        if self.engine.gemini_api_key:
            return self.engine.gemini_api_key
        
        # Try environment variable
        env_key = os.getenv('GEMINI_API_KEY')
        if env_key:
            return env_key
        
        raise ValueError("Gemini API key not found. Set GEMINI_API_KEY environment variable or configure in config file.")
    
    def is_voice_mode(self) -> bool:
        """Check if voice mode is the primary interface"""
        return self.ui.primary_interface == "voice" and self.voice.enabled
    
    def is_web_mode(self) -> bool:
        """Check if web UI is enabled"""
        return self.ui.web_ui_enabled
    
    def is_local_inference(self) -> bool:
        """Check if using local inference"""
        return self.engine.primary_engine in ["ollama", "vllm"]
    
    def validate(self) -> bool:
        """Validate configuration"""
        # Check if required API keys are present for selected engine
        if self.engine.primary_engine == "gemini_live":
            if not self.get_gemini_api_key():
                print("Warning: Gemini API key not configured")
                return False
        
        if self.engine.primary_engine == "openai" and not self.engine.openai_api_key:
            print("Warning: OpenAI API key not configured")
            return False
            
        return True


# Global config instance
_config: Optional[UnifiedConfig] = None

def get_config(config_path: Optional[Path] = None) -> UnifiedConfig:
    """Get global configuration instance"""
    global _config
    if _config is None:
        _config = UnifiedConfig(config_path)
    return _config

def reload_config() -> UnifiedConfig:
    """Reload configuration from file"""
    global _config
    _config = None
    return get_config()
