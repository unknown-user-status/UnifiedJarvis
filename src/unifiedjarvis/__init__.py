"""
UnifiedJarvis - OpenJarvis Framework + Jarvis-MK37 Voice Capabilities

A unified AI assistant combining the modular architecture of OpenJarvis
with the ultra-low latency voice capabilities of Jarvis-MK37.
"""

__version__ = "0.4.0"
__author__ = "Unified Jarvis Contributors"

from .config import UnifiedConfig
from .engine import GeminiLiveEngine

__all__ = [
    "UnifiedConfig",
    "GeminiLiveEngine",
]
