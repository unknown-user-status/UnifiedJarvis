"""
UnifiedJarvis Conversation History (Short-term Memory)
Manages conversation context for the current session.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal
from collections import deque
from pathlib import Path
import json

from unifiedjarvis.config import get_config


@dataclass
class Message:
    """A single message in the conversation."""
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    tool_calls: list[dict] = field(default_factory=list)
    tool_results: list[dict] = field(default_factory=list)


@dataclass
class ConversationHistory:
    """Manages conversation history for a session."""
    messages: deque[Message] = field(default_factory=lambda: deque(maxlen=100))
    session_id: str = field(default_factory=lambda: datetime.now().strftime("%Y%m%d_%H%M%S"))
    
    def add_message(self, role: Literal["user", "assistant", "system"], content: str, 
                   tool_calls: list[dict] | None = None,
                   tool_results: list[dict] | None = None) -> None:
        """Add a message to the conversation history."""
        msg = Message(
            role=role,
            content=content,
            tool_calls=tool_calls or [],
            tool_results=tool_results or []
        )
        self.messages.append(msg)
    
    def get_recent_context(self, max_messages: int = 10, 
                          include_system: bool = False) -> list[dict]:
        """Get recent conversation context as a list of message dicts."""
        recent = list(self.messages)[-max_messages:]
        
        context = []
        for msg in recent:
            if not include_system and msg.role == "system":
                continue
            context.append({
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp
            })
            if msg.tool_calls:
                context[-1]["tool_calls"] = msg.tool_calls
            if msg.tool_results:
                context[-1]["tool_results"] = msg.tool_results
        
        return context
    
    def get_full_history(self) -> list[dict]:
        """Get the complete conversation history."""
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp,
                "tool_calls": msg.tool_calls,
                "tool_results": msg.tool_results
            }
            for msg in self.messages
        ]
    
    def clear(self) -> None:
        """Clear the conversation history."""
        self.messages.clear()
    
    def save_to_file(self, path: Path | None = None) -> None:
        """Save conversation history to a JSON file."""
        if path is None:
            config = get_config()
            storage_path = config.memory.storage_path if config.memory.storage_path else (Path.home() / ".unifiedjarvis" / "memory")
            base_dir = Path(storage_path)
            base_dir.mkdir(parents=True, exist_ok=True)
            path = base_dir / f"conversation_{self.session_id}.json"
        
        history = {
            "session_id": self.session_id,
            "messages": self.get_full_history()
        }
        
        path.write_text(json.dumps(history, indent=2, ensure_ascii=False), 
                       encoding="utf-8")
    
    def load_from_file(self, path: Path) -> None:
        """Load conversation history from a JSON file."""
        data = json.loads(path.read_text(encoding="utf-8"))
        self.session_id = data.get("session_id", self.session_id)
        self.messages.clear()
        
        for msg_data in data.get("messages", []):
            msg = Message(
                role=msg_data["role"],
                content=msg_data["content"],
                timestamp=msg_data.get("timestamp", datetime.now().isoformat()),
                tool_calls=msg_data.get("tool_calls", []),
                tool_results=msg_data.get("tool_results", [])
            )
            self.messages.append(msg)
    
    def get_summary(self) -> str:
        """Get a brief summary of the conversation."""
        if not self.messages:
            return "No conversation history."
        
        user_msgs = sum(1 for m in self.messages if m.role == "user")
        assistant_msgs = sum(1 for m in self.messages if m.role == "assistant")
        tool_calls = sum(len(m.tool_calls) for m in self.messages)
        
        return (f"Session {self.session_id}: {len(self.messages)} messages "
                f"({user_msgs} user, {assistant_msgs} assistant, {tool_calls} tool calls)")


# Global conversation history instance
_current_history: ConversationHistory | None = None


def get_conversation_history() -> ConversationHistory:
    """Get or create the current conversation history."""
    global _current_history
    if _current_history is None:
        _current_history = ConversationHistory()
    return _current_history


def reset_conversation_history() -> ConversationHistory:
    """Reset the conversation history for a new session."""
    global _current_history
    _current_history = ConversationHistory()
    return _current_history


def add_message(role: Literal["user", "assistant", "system"], content: str,
               tool_calls: list[dict] | None = None,
               tool_results: list[dict] | None = None) -> None:
    """Add a message to the current conversation history."""
    history = get_conversation_history()
    history.add_message(role, content, tool_calls, tool_results)


def get_recent_context(max_messages: int = 10, 
                      include_system: bool = False) -> list[dict]:
    """Get recent conversation context."""
    history = get_conversation_history()
    return history.get_recent_context(max_messages, include_system)


def clear_history() -> None:
    """Clear the current conversation history."""
    history = get_conversation_history()
    history.clear()


def save_conversation(path: Path | None = None) -> None:
    """Save the current conversation to a file."""
    history = get_conversation_history()
    history.save_to_file(path)
