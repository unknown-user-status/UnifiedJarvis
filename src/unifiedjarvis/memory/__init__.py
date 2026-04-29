"""UnifiedJarvis Memory System

Provides both long-term persistent memory and short-term conversation history.
Long-term memory mirrors the OpenJarvis/Jarvis-MK37 system with categories.
Short-term memory maintains conversation context for current session.
"""

from unifiedjarvis.memory.memory_manager import (
    load_memory,
    save_memory,
    update_memory,
    format_memory_for_prompt,
    remember,
    forget,
)
from unifiedjarvis.memory.conversation_history import (
    ConversationHistory,
    add_message,
    get_recent_context,
    clear_history,
    get_conversation_history,
    save_conversation,
)

__all__ = [
    # Long-term memory
    "load_memory",
    "save_memory",
    "update_memory",
    "format_memory_for_prompt",
    "remember",
    "forget",
    # Short-term conversation history
    "ConversationHistory",
    "add_message",
    "get_recent_context",
    "clear_history",
    "get_conversation_history",
    "save_conversation",
]
