"""
Tools Integration for UnifiedJarvis

Converts Jarvis-MK37's action modules into OpenJarvis-compatible tools.
"""

import asyncio
import importlib
import inspect
from typing import Any, Dict, List, Optional, Callable
from pathlib import Path
from dataclasses import dataclass
import json

from ..config import get_config


@dataclass
class ToolMetadata:
    """Metadata for a tool"""
    name: str
    description: str
    parameters: Dict[str, Any]
    category: str = "general"
    source: str = "unifiedjarvis"  # jarvis_mk37, openjarvis, or unifiedjarvis


class Tool:
    """
    Base tool class for UnifiedJarvis.
    
    Provides a unified interface for tools from both Jarvis-MK37
    and OpenJarvis frameworks.
    """
    
    def __init__(self, metadata: ToolMetadata, function: Callable):
        self.metadata = metadata
        self.function = function
    
    async def execute(self, **kwargs) -> Any:
        """Execute the tool with given parameters"""
        try:
            if inspect.iscoroutinefunction(self.function):
                return await self.function(**kwargs)
            else:
                return self.function(**kwargs)
        except Exception as e:
            raise RuntimeError(f"Tool execution failed: {e}")
    
    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for LLM function calling"""
        return {
            "name": self.metadata.name,
            "description": self.metadata.description,
            "parameters": self.metadata.parameters,
        }


class ToolRegistry:
    """
    Registry for all tools in UnifiedJarvis.
    
    Manages tools from both Jarvis-MK37 actions and OpenJarvis tools,
    providing a unified interface for tool discovery and execution.
    """
    
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        self._categories: Dict[str, List[str]] = {}
        self._load_builtin_tools()
    
    def _load_builtin_tools(self) -> None:
        """Load built-in tools from Jarvis-MK37 and OpenJarvis"""
        config = get_config()
        
        # Load Jarvis-MK37 actions if enabled
        if config.tools.jarvis_actions_enabled:
            self._load_jarvis_actions()
        
        # Load OpenJarvis tools
        self._load_openjarvis_tools()
    
    def _load_jarvis_actions(self) -> None:
        """Load Jarvis-MK37 action modules as tools"""
        jarvis_actions_dir = Path("../Jarvis-MK37/actions")
        
        if not jarvis_actions_dir.exists():
            print(f"Jarvis-MK37 actions directory not found: {jarvis_actions_dir}")
            return
        
        action_files = list(jarvis_actions_dir.glob("*.py"))
        
        for action_file in action_files:
            if action_file.name.startswith("_"):
                continue
            
            try:
                module_name = action_file.stem
                spec = importlib.util.spec_from_file_location(
                    f"actions.{module_name}",
                    action_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Find main function in module (usually same name as file)
                func_name = module_name
                if hasattr(module, func_name):
                    func = getattr(module, func_name)
                    self._register_jarvis_action(module_name, func)
                
            except Exception as e:
                print(f"Failed to load action {action_file.name}: {e}")
    
    def _register_jarvis_action(self, name: str, func: Callable) -> None:
        """Register a Jarvis-MK37 action as a tool"""
        # Extract metadata from function docstring or create default
        description = func.__doc__ or f"Jarvis-MK37 action: {name}"
        
        # Try to extract parameters from function signature
        sig = inspect.signature(func)
        parameters = {
            "type": "OBJECT",
            "properties": {},
            "required": []
        }
        
        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue
            
            param_type = "STRING"
            if param.annotation != inspect.Parameter.empty:
                param_type = str(param.annotation).upper()
            
            parameters["properties"][param_name] = {
                "type": param_type,
                "description": f"Parameter: {param_name}"
            }
            
            if param.default == inspect.Parameter.empty:
                parameters["required"].append(param_name)
        
        metadata = ToolMetadata(
            name=name,
            description=description,
            parameters=parameters,
            category="jarvis_action",
            source="jarvis_mk37"
        )
        
        tool = Tool(metadata, func)
        self.register_tool(tool)
    
    def _load_openjarvis_tools(self) -> None:
        """Load OpenJarvis tools (placeholder for future integration)"""
        # This will be implemented when OpenJarvis tools are integrated
        pass
    
    def register_tool(self, tool: Tool) -> None:
        """Register a tool in the registry"""
        self._tools[tool.metadata.name] = tool
        
        # Add to category
        category = tool.metadata.category
        if category not in self._categories:
            self._categories[category] = []
        self._categories[category].append(tool.metadata.name)
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """Get a tool by name"""
        return self._tools.get(name)
    
    def list_tools(self, category: Optional[str] = None) -> List[str]:
        """List all tools, optionally filtered by category"""
        if category:
            return self._categories.get(category, [])
        return list(self._tools.keys())
    
    def get_tools_schemas(self) -> List[Dict[str, Any]]:
        """Get all tool schemas for LLM function calling"""
        return [tool.get_schema() for tool in self._tools.values()]
    
    async def execute_tool(self, name: str, **kwargs) -> Any:
        """Execute a tool by name"""
        tool = self.get_tool(name)
        if not tool:
            raise ValueError(f"Tool not found: {name}")
        
        return await tool.execute(**kwargs)
    
    def get_tools_by_source(self, source: str) -> List[Tool]:
        """Get all tools from a specific source"""
        return [
            tool for tool in self._tools.values()
            if tool.metadata.source == source
        ]


# Global tool registry instance
_registry: Optional[ToolRegistry] = None

def get_tool_registry() -> ToolRegistry:
    """Get global tool registry instance"""
    global _registry
    if _registry is None:
        _registry = ToolRegistry()
    return _registry


# Convenience functions for common Jarvis-MK37 actions
async def open_app(app_name: str) -> str:
    """Open an application on the computer"""
    try:
        # Try to import from Jarvis-MK37
        import sys
        jarvis_path = Path("../Jarvis-MK37")
        if jarvis_path.exists():
            sys.path.insert(0, str(jarvis_path))
            from actions.open_app import open_app as jarvis_open_app
            result = jarvis_open_app(app_name)
            return f"Opened {app_name}"
        else:
            # Fallback implementation
            return f"Would open {app_name} (Jarvis-MK37 not available)"
    except Exception as e:
        return f"Failed to open {app_name}: {e}"


async def web_search(query: str) -> str:
    """Search the web for information"""
    try:
        from duckduckgo_search import DDGS
        ddgs = DDGS()
        results = list(ddgs.text(query, max_results=5))
        if results:
            return "\n".join([f"{r['title']}: {r['body']}" for r in results])
        return "No results found"
    except Exception as e:
        return f"Search failed: {e}"


async def computer_control(action: str, **kwargs) -> str:
    """Execute computer control commands"""
    try:
        import pyautogui
        if action == "type":
            text = kwargs.get("text", "")
            pyautogui.write(text)
            return f"Typed: {text}"
        elif action == "click":
            x = kwargs.get("x", 0)
            y = kwargs.get("y", 0)
            pyautogui.click(x, y)
            return f"Clicked at ({x}, {y})"
        elif action == "screenshot":
            screenshot = pyautogui.screenshot()
            return "Screenshot taken"
        else:
            return f"Unknown action: {action}"
    except Exception as e:
        return f"Computer control failed: {e}"


# Register basic tools
def register_basic_tools(registry: ToolRegistry) -> None:
    """Register basic tools for testing"""
    
    # Open app tool
    open_app_metadata = ToolMetadata(
        name="open_app",
        description="Open an application on the computer",
        parameters={
            "type": "OBJECT",
            "properties": {
                "app_name": {
                    "type": "STRING",
                    "description": "Name of the application to open"
                }
            },
            "required": ["app_name"]
        },
        category="system",
        source="unifiedjarvis"
    )
    registry.register_tool(Tool(open_app_metadata, open_app))
    
    # Web search tool
    web_search_metadata = ToolMetadata(
        name="web_search",
        description="Search the web for information",
        parameters={
            "type": "OBJECT",
            "properties": {
                "query": {
                    "type": "STRING",
                    "description": "Search query"
                }
            },
            "required": ["query"]
        },
        category="information",
        source="unifiedjarvis"
    )
    registry.register_tool(Tool(web_search_metadata, web_search))
    
    # Computer control tool
    computer_control_metadata = ToolMetadata(
        name="computer_control",
        description="Execute computer control commands",
        parameters={
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "Action to perform (type, click, screenshot)"
                },
                "text": {
                    "type": "STRING",
                    "description": "Text to type (for type action)"
                },
                "x": {
                    "type": "INTEGER",
                    "description": "X coordinate (for click action)"
                },
                "y": {
                    "type": "INTEGER", 
                    "description": "Y coordinate (for click action)"
                }
            },
            "required": ["action"]
        },
        category="system",
        source="unifiedjarvis"
    )
    registry.register_tool(Tool(computer_control_metadata, computer_control))
