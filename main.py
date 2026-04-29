"""
UnifiedJarvis Main Application

Standalone application integrating all UnifiedJarvis functionality:
- Voice mode with Gemini Live API
- Multi-engine support (Gemini Live, Ollama, OpenAI, Anthropic)
- Tool calling system
- Memory management
- Real-time audio processing
- Complete voice interaction loop
"""

import asyncio
import sys
import json
import traceback
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import threading

# UnifiedJarvis imports
from unifiedjarvis.config import get_config, UnifiedConfig
from unifiedjarvis.engine import (
    GeminiLiveEngine, 
    get_engine_manager,
    EngineManager,
    EngineType
)
from unifiedjarvis.speech import AudioPipeline, VoiceActivityDetector
from unifiedjarvis.speech.assistant import VoiceAssistant, VoiceAssistantConfig
from unifiedjarvis.memory import (
    load_memory,
    update_memory,
    format_memory_for_prompt,
    remember,
    forget,
    get_conversation_history,
    add_message,
    save_conversation,
)
from unifiedjarvis.tools import get_tool_registry, register_basic_tools, Tool


# ── Configuration ────────────────────────────────────────────────────────────

def get_base_dir() -> Path:
    """Get the base directory for the application"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent


BASE_DIR = get_base_dir()
CONFIG_PATH = BASE_DIR / "config" / "unified_config.json"
DEFAULT_MODEL = "models/gemini-2.5-flash-native-audio-preview-12-2025"
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_SIZE = 1024


# ── Tool Declarations ───────────────────────────────────────────────────────────

TOOL_DECLARATIONS = [
    {
        "name": "web_search",
        "description": "Searches the web for any information.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "Search query"},
            },
            "required": ["query"]
        }
    },
    {
        "name": "computer_control",
        "description": "Execute computer control commands (type, click, hotkeys, etc.)",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "Type of action"},
                "text": {"type": "STRING", "description": "Text to type"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "open_app",
        "description": "Open an application on the computer",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "app_name": {"type": "STRING", "description": "Application name"},
            },
            "required": ["app_name"]
        }
    },
    {
        "name": "file_controller",
        "description": "Manage files and folders",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "Action to perform"},
                "path": {"type": "STRING", "description": "File/folder path"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "remember_info",
        "description": "Save important information to long-term memory",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "key": {"type": "STRING", "description": "Memory key"},
                "value": {"type": "STRING", "description": "Information to remember"},
                "category": {"type": "STRING", "description": "Memory category (identity, preferences, projects, relationships, wishes, notes)"},
            },
            "required": ["key", "value"]
        }
    },
    {
        "name": "get_memory",
        "description": "Retrieve information from long-term memory",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "key": {"type": "STRING", "description": "Memory key to retrieve"},
                "category": {"type": "STRING", "description": "Memory category"},
            },
            "required": []
        }
    },
    {
        "name": "shutdown_assistant",
        "description": "Shut down the UnifiedJarvis assistant",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": []
        }
    },
]


# ── Tool Execution Functions ─────────────────────────────────────────────────────

async def execute_tool_function(tool_name: str, tool_args: Dict[str, Any]) -> str:
    """Execute a tool function by name"""
    
    try:
        if tool_name == "web_search":
            from unifiedjarvis.tools import web_search
            query = tool_args.get("query", "")
            result = await web_search(query)
            return f"Web search result: {result}"
        
        elif tool_name == "computer_control":
            from unifiedjarvis.tools import computer_control
            action = tool_args.get("action", "")
            text = tool_args.get("text", "")
            result = await computer_control(action, text)
            return f"Computer control: {result}"
        
        elif tool_name == "open_app":
            from unifiedjarvis.tools import open_app
            app_name = tool_args.get("app_name", "")
            result = await open_app(app_name)
            return f"Opened {app_name}"
        
        elif tool_name == "file_controller":
            from unifiedjarvis.tools import file_controller
            action = tool_args.get("action", "")
            path = tool_args.get("path", "")
            result = await file_controller(action, path)
            return f"File operation: {result}"
        
        elif tool_name == "remember_info":
            key = tool_args.get("key", "")
            value = tool_args.get("value", "")
            category = tool_args.get("category", "notes")
            result = remember(key, value, category)
            return result
        
        elif tool_name == "get_memory":
            memory = load_memory()
            category = tool_args.get("category", "")
            key = tool_args.get("key", "")
            
            if category and category in memory:
                if key and key in memory[category]:
                    entry = memory[category][key]
                    value = entry.get("value") if isinstance(entry, dict) else entry
                    return f"{category}/{key}: {value}"
                return f"Memory in {category}: {list(memory[category].keys())}"
            elif key:
                # Search all categories
                for cat, items in memory.items():
                    if key in items:
                        entry = items[key]
                        value = entry.get("value") if isinstance(entry, dict) else entry
                        return f"{cat}/{key}: {value}"
                return f"Key '{key}' not found in memory"
            else:
                return format_memory_for_prompt(memory)
        
        elif tool_name == "shutdown_assistant":
            return "SHUTDOWN"
        
        else:
            return f"Tool {tool_name} not implemented yet"
            
    except Exception as e:
        error_msg = f"Error executing {tool_name}: {str(e)}"
        print(f"❌ {error_msg}")
        traceback.print_exc()
        return error_msg


# ── Main Application Class ──────────────────────────────────────────────────────

class UnifiedJarvisApp:
    """
    Main UnifiedJarvis application
    
    Provides complete voice assistant functionality with:
    - Multi-engine support
    - Tool calling
    - Memory management
    - Real-time audio processing
    """
    
    def __init__(self, config: Optional[UnifiedConfig] = None):
        self.config = config or get_config()
        self.engine_manager: Optional[EngineManager] = None
        self.voice_assistant: Optional[VoiceAssistant] = None
        self._running = False
        self._shutdown_requested = False
        
        # Tool registry
        self.tool_registry = get_tool_registry()
        register_basic_tools(self.tool_registry)
        
        # Register custom tools
        self._register_custom_tools()
    
    def _register_custom_tools(self):
        """Register custom tools for Gemini Live"""
        for tool_decl in TOOL_DECLARATIONS:
            async def tool_wrapper(**kwargs):
                return await execute_tool_function(tool_decl["name"], kwargs)
            
            tool = Tool(
                metadata=type('Metadata', (), {
                    'name': tool_decl["name"],
                    'description': tool_decl["description"],
                    'parameters': tool_decl["parameters"],
                    'category': 'custom'
                })(),
                function=tool_wrapper
            )
            self.tool_registry.register_tool(tool)
    
    async def initialize(self):
        """Initialize the application"""
        print("🤖 Initializing UnifiedJarvis...")
        
        # Initialize engine manager
        self.engine_manager = get_engine_manager()
        print(f"✓ Engine manager initialized")
        
        # Check available engines
        available = self.engine_manager.list_available_engines()
        print(f"✓ Available engines: {', '.join(available)}")
        
        # Initialize voice assistant
        self.voice_assistant = VoiceAssistant()
        await self.voice_assistant.initialize()
        print(f"✓ Voice assistant initialized")
        
        # Load memory
        memory = load_memory()
        print(f"✓ Memory loaded ({sum(len(items) for items in memory.values())} items)")
        
        print("✓ UnifiedJarvis initialized successfully")
    
    async def run_voice_mode(self):
        """Run voice mode"""
        print("\n" + "="*60)
        print("🎙️  UnifiedJarvis Voice Mode")
        print("="*60)
        print("📝 Instructions:")
        print("  - Speak naturally to interact")
        print("  - Say 'shutdown' to stop")
        print("  - Press Ctrl+C to exit")
        print("="*60 + "\n")
        
        self._running = True
        
        try:
            await self.voice_assistant.run_conversation_loop()
        except KeyboardInterrupt:
            print("\n👋 Voice mode stopped by user")
        except Exception as e:
            print(f"\n❌ Error in voice mode: {e}")
            traceback.print_exc()
        finally:
            self._running = False
    
    async def run_text_mode(self):
        """Run text mode"""
        print("\n" + "="*60)
        print("📝 UnifiedJarvis Text Mode")
        print("="*60)
        print("Type 'exit' to return to menu")
        print("="*60 + "\n")
        
        self._running = True
        
        try:
            while self._running:
                # Get user input
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    break
                
                # Add to conversation history
                add_message("user", user_input)
                
                # Get engine and generate response
                try:
                    engine = self.engine_manager.get_engine()
                    
                    # Build system prompt with memory
                    memory = load_memory()
                    system_prompt = format_memory_for_prompt(memory)
                    
                    # Generate response
                    if hasattr(engine, 'generate'):
                        response = await engine.generate(user_input, system_prompt=system_prompt)
                    else:
                        response = "This engine doesn't support text generation"
                    
                    # Add assistant response to history
                    add_message("assistant", response)
                    
                    print(f"Assistant: {response}\n")
                    
                except Exception as e:
                    print(f"❌ Error: {e}\n")
                    add_message("system", f"Error: {e}")
        
        except KeyboardInterrupt:
            print("\n👋 Text mode stopped by user")
        finally:
            self._running = False
    
    async def run_interactive_menu(self):
        """Run interactive menu"""
        while not self._shutdown_requested:
            print("\n" + "="*60)
            print("🤖 UnifiedJarvis Main Menu")
            print("="*60)
            print("1. Voice Mode")
            print("2. Text Mode")
            print("3. Memory Management")
            print("4. Engine Status")
            print("5. System Diagnostics")
            print("6. Configuration Info")
            print("0. Exit")
            print("="*60)
            
            try:
                choice = input("\nSelect option (0-6): ").strip()
                
                if choice == "0":
                    print("\n👋 Shutting down...")
                    self._shutdown_requested = True
                    break
                
                elif choice == "1":
                    await self.run_voice_mode()
                
                elif choice == "2":
                    await self.run_text_mode()
                
                elif choice == "3":
                    await self.memory_menu()
                
                elif choice == "4":
                    await self.show_engine_status()
                
                elif choice == "5":
                    await self.run_diagnostics()
                
                elif choice == "6":
                    await self.show_config_info()
                
                else:
                    print("❌ Invalid option. Please try again.")
            
            except KeyboardInterrupt:
                print("\n👋 Interrupted")
                self._shutdown_requested = True
                break
    
    async def memory_menu(self):
        """Memory management submenu"""
        while True:
            print("\n🧠 Memory Management")
            print("-" * 40)
            print("1. View all memory")
            print("2. View specific category")
            print("3. Remember something")
            print("4. Forget something")
            print("5. View conversation history")
            print("0. Back to main menu")
            print("-" * 40)
            
            try:
                choice = input("Select option (0-5): ").strip()
                
                if choice == "0":
                    break
                
                elif choice == "1":
                    memory = load_memory()
                    print("\nLong-term Memory:")
                    for cat, items in memory.items():
                        if items:
                            print(f"\n{cat.upper()}:")
                            for key, entry in items.items():
                                value = entry.get("value") if isinstance(entry, dict) else entry
                                print(f"  • {key}: {value}")
                
                elif choice == "2":
                    category = input("Enter category (identity/preferences/projects/relationships/wishes/notes): ").strip()
                    memory = load_memory()
                    if category in memory:
                        print(f"\n{category.upper()}:")
                        for key, entry in memory[category].items():
                            value = entry.get("value") if isinstance(entry, dict) else entry
                            print(f"  • {key}: {value}")
                    else:
                        print(f"Category '{category}' not found")
                
                elif choice == "3":
                    key = input("Enter key: ").strip()
                    value = input("Enter value: ").strip()
                    category = input("Enter category (default: notes): ").strip() or "notes"
                    result = remember(key, value, category)
                    print(f"\n{result}")
                
                elif choice == "4":
                    key = input("Enter key to forget: ").strip()
                    category = input("Enter category (default: notes): ").strip() or "notes"
                    result = forget(key, category)
                    print(f"\n{result}")
                
                elif choice == "5":
                    history = get_conversation_history()
                    print(f"\nSession: {history.session_id}")
                    print(f"Total messages: {len(history.messages)}")
                    for msg in list(history.messages)[-10:]:
                        role = msg.role.upper()
                        content = msg.content[:80] + "..." if len(msg.content) > 80 else msg.content
                        print(f"[{msg.timestamp}] {role}: {content}")
                
                else:
                    print("❌ Invalid option")
            
            except KeyboardInterrupt:
                print("\nReturning to main menu")
                break
    
    async def show_engine_status(self):
        """Show engine status"""
        print("\n⚙️ Engine Status")
        print("-" * 40)
        
        try:
            available = self.engine_manager.list_available_engines()
            all_engines = self.engine_manager.list_all_engines()
            
            for engine_name in all_engines:
                status = self.engine_manager.get_engine_info(engine_name)
                available_str = "✓" if status.get("available") else "✗"
                engine_type = status.get("type", "unknown")
                description = status.get("description", "No description")
                
                print(f"\n{available_str} {engine_name}")
                print(f"  Type: {engine_type}")
                print(f"  Description: {description}")
                
                if status.get("model"):
                    print(f"  Model: {status['model']}")
            
            print("\n" + "-" * 40)
            print(f"Available engines: {', '.join(available)}")
            print(f"Primary engine: {self.engine_manager._primary_engine}")
        
        except Exception as e:
            print(f"❌ Error getting engine info: {e}")
    
    async def run_diagnostics(self):
        """Run system diagnostics"""
        print("\n🔍 System Diagnostics")
        print("-" * 40)
        
        # Python version
        python_version = sys.version_info
        print(f"Python: {python_version.major}.{python_version.minor}.{python_version.micro}")
        
        # Configuration
        try:
            config = get_config()
            print(f"✓ Configuration loaded")
            print(f"  Primary engine: {config.engine.primary_engine}")
            print(f"  Voice enabled: {config.voice.enabled}")
            print(f"  Memory enabled: {config.memory.enabled}")
        except Exception as e:
            print(f"✗ Configuration error: {e}")
        
        # Memory
        try:
            memory = load_memory()
            total_items = sum(len(items) for items in memory.values())
            print(f"✓ Memory: {total_items} items")
        except Exception as e:
            print(f"✗ Memory error: {e}")
        
        # Tools
        try:
            tools = self.tool_registry.list_tools()
            print(f"✓ Tools: {len(tools)} available")
        except Exception as e:
            print(f"✗ Tools error: {e}")
        
        print("-" * 40)
    
    async def show_config_info(self):
        """Show configuration info"""
        print("\n📋 Configuration Info")
        print("-" * 40)
        
        try:
            config = get_config()
            print(f"Engine: {config.engine.primary_engine}")
            print(f"Voice Mode: {'enabled' if config.voice.enabled else 'disabled'}")
            print(f"Primary Interface: {config.ui.primary_interface}")
            print(f"Memory Backend: {config.memory.backend}")
            print(f"OS: {config.system.os_system}")
            print(f"Debug Mode: {config.system.debug_mode}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("-" * 40)
    
    async def shutdown(self):
        """Shutdown the application"""
        print("\n🔄 Shutting down...")
        
        # Save conversation history
        try:
            save_conversation()
            print("✓ Conversation history saved")
        except Exception as e:
            print(f"⚠ Failed to save conversation: {e}")
        
        # Shutdown voice assistant
        if self.voice_assistant:
            try:
                await self.voice_assistant.shutdown()
                print("✓ Voice assistant shutdown")
            except Exception as e:
                print(f"⚠ Voice assistant shutdown error: {e}")
        
        print("✓ UnifiedJarvis shutdown complete")
    
    async def run(self, mode: str = "interactive"):
        """Run the application"""
        await self.initialize()
        
        try:
            if mode == "voice":
                await self.run_voice_mode()
            elif mode == "text":
                await self.run_text_mode()
            elif mode == "interactive":
                await self.run_interactive_menu()
            else:
                print(f"❌ Unknown mode: {mode}")
                print("Available modes: voice, text, interactive")
        finally:
            await self.shutdown()


# ── Main Entry Point ─────────────────────────────────────────────────────────────

async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="UnifiedJarvis AI Assistant")
    parser.add_argument("--mode", choices=["voice", "text", "interactive"], 
                       default="interactive", help="Operation mode")
    parser.add_argument("--config", type=str, help="Path to config file")
    
    args = parser.parse_args()
    
    # Load custom config if provided
    config = None
    if args.config:
        config = UnifiedConfig(Path(args.config))
    
    # Create and run app
    app = UnifiedJarvisApp(config)
    await app.run(mode=args.mode)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 UnifiedJarvis stopped")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        traceback.print_exc()
