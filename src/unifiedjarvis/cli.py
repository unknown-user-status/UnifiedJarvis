"""
CLI Entry Point for UnifiedJarvis

Provides command-line interface for the unified AI assistant,
supporting both voice mode (from Jarvis-MK37) and standard commands.
"""

import click
import asyncio
import sys
from pathlib import Path
from typing import Optional

from .config import get_config, UnifiedConfig
from .engine import GeminiLiveEngine, create_engine, get_engine_manager
from .speech import AudioPipeline, VoiceActivityDetector
from .speech.assistant import VoiceAssistant, main as voice_assistant_main
from .tools import get_tool_registry, register_basic_tools
from .memory import (
    load_memory,
    format_memory_for_prompt,
    remember as remember_memory,
    forget as forget_memory,
    get_conversation_history,
    save_conversation,
)
from .ui import create_web_server, WebServerConfig


@click.group()
@click.version_option(version="0.4.0")
def main():
    """UnifiedJarvis - OpenJarvis Framework + Jarvis-MK37 Voice Capabilities"""
    pass


@main.command()
@click.option('--config', '-c', type=click.Path(), help='Path to config file')
def init(config: Optional[str]):
    """Initialize UnifiedJarvis configuration"""
    config_path = Path(config) if config else None
    unified_config = UnifiedConfig(config_path)
    
    click.echo("✓ Configuration initialized")
    click.echo(f"  Config file: {unified_config.config_path}")
    click.echo(f"  Primary engine: {unified_config.engine.primary_engine}")
    click.echo(f"  Voice mode: {'enabled' if unified_config.voice.enabled else 'disabled'}")
    click.echo(f"  Primary interface: {unified_config.ui.primary_interface}")
    
    # Validate configuration
    if unified_config.validate():
        click.echo("✓ Configuration is valid")
    else:
        click.echo("⚠ Configuration has issues (see warnings above)")
    
    click.echo("\nNext steps:")
    click.echo("  1. Set up your API keys (if using cloud engines)")
    click.echo("  2. Run 'unifiedjarvis voice' for voice mode")
    click.echo("  3. Run 'unifiedjarvis ask \"your question\"' for text mode")


@main.command()
@click.argument('question')
@click.option('--engine', '-e', help='Engine to use')
def ask(question: str, engine: Optional[str]):
    """Ask a question in text mode"""
    async def _ask():
        config = get_config()
        
        # Override engine if specified
        if engine:
            config.engine.primary_engine = engine
        
        # Get tool registry
        registry = get_tool_registry()
        register_basic_tools(registry)
        
        click.echo(f"Question: {question}")
        click.echo(f"Using engine: {config.engine.primary_engine}")
        
        # For now, just echo the question (full implementation coming)
        click.echo("\nAnswer: Text mode implementation in progress...")
        click.echo(f"Available tools: {len(registry.list_tools())}")
    
    asyncio.run(_ask())


@main.command()
@click.option('--engine', '-e', help='Engine to use')
def voice(engine: Optional[str]):
    """Start voice mode (Jarvis-MK37 style with full interaction loop)"""
    async def _voice():
        config = get_config()
        
        # Override engine if specified
        if engine:
            config.engine.primary_engine = engine
        
        if not config.voice.enabled:
            click.echo("Voice mode is disabled in configuration")
            click.echo("Enable it with: config.voice.enabled = True")
            return
        
        click.echo("🎙️  Starting UnifiedJarvis Voice Assistant...")
        click.echo(f"Engine: {config.engine.primary_engine}")
        
        try:
            # Use the complete voice assistant
            await voice_assistant_main()
                
        except KeyboardInterrupt:
            click.echo("\n👋 Voice Assistant stopped")
        except Exception as e:
            click.echo(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    try:
        asyncio.run(_voice())
    except KeyboardInterrupt:
        click.echo("\n👋 Stopped")


@main.command()
def tools():
    """List available tools"""
    registry = get_tool_registry()
    register_basic_tools(registry)
    
    click.echo("Available Tools:")
    click.echo("=" * 50)
    
    for category in registry._categories:
        click.echo(f"\n{category.upper()}:")
        for tool_name in registry._categories[category]:
            tool = registry.get_tool(tool_name)
            click.echo(f"  • {tool.metadata.name}")
            click.echo(f"    {tool.metadata.description}")


@main.command()
def engines():
    """List available engines and their status"""
    try:
        manager = get_engine_manager()
        available = manager.list_available_engines()
        all_engines = manager.list_all_engines()
        
        click.echo("Engine Status:")
        click.echo("=" * 50)
        
        for engine_name in all_engines:
            status = manager.get_engine_info(engine_name)
            available_str = "✓" if status.get("available") else "✗"
            engine_type = status.get("type", "unknown")
            description = status.get("description", "No description")
            
            click.echo(f"\n{available_str} {engine_name}")
            click.echo(f"  Type: {engine_type}")
            click.echo(f"  Description: {description}")
            
            if status.get("model"):
                click.echo(f"  Model: {status['model']}")
            
            if status.get("error"):
                click.echo(f"  Error: {status['error']}")
        
        click.echo("\n" + "=" * 50)
        click.echo(f"Available engines: {', '.join(available)}")
        click.echo(f"Primary engine: {manager._primary_engine}")
        
    except Exception as e:
        click.echo(f"Error getting engine info: {e}")


@main.command()
@click.option('--format', '-f', type=click.Choice(['json', 'text']), default='text')
def config_info(format: str):
    """Show current configuration"""
    config = get_config()
    
    if format == 'json':
        import json
        config_dict = {
            'engine': config.engine.__dict__,
            'voice': config.voice.__dict__,
            'memory': config.memory.__dict__,
            'tools': config.tools.__dict__,
            'ui': config.ui.__dict__,
            'system': config.system.__dict__,
        }
        click.echo(json.dumps(config_dict, indent=2))
    else:
        click.echo("UnifiedJarvis Configuration")
        click.echo("=" * 50)
        click.echo(f"Engine: {config.engine.primary_engine}")
        click.echo(f"Voice Mode: {'enabled' if config.voice.enabled else 'disabled'}")
        click.echo(f"Primary Interface: {config.ui.primary_interface}")
        click.echo(f"Memory Backend: {config.memory.backend}")
        click.echo(f"OS: {config.system.os_system}")
        click.echo(f"Debug Mode: {config.system.debug_mode}")


@main.command()
@click.option('--host', '-h', default='127.0.0.1', help='Host to bind to')
@click.option('--port', '-p', default=8000, type=int, help='Port to bind to')
@click.option('--debug', is_flag=True, help='Enable debug mode')
def web(host: str, port: int, debug: bool):
    """Start the web UI server"""
    try:
        config = WebServerConfig(host=host, port=port, debug=debug)
        server = create_web_server(config)
        
        click.echo(f"🌐 Starting UnifiedJarvis Web Server...")
        click.echo(f"   URL: http://{host}:{port}")
        click.echo(f"   Press Ctrl+C to stop")
        
        server.run()
        
    except ImportError as e:
        click.echo(f"✗ Web server requires FastAPI: {e}")
        click.echo("  Install with: pip install fastapi uvicorn")
    except KeyboardInterrupt:
        click.echo("\n👋 Web server stopped")
    except Exception as e:
        click.echo(f"✗ Error: {e}")


@main.command()
def doctor():
    """Check system health and dependencies"""
    click.echo("🔍 UnifiedJarvis System Check")
    click.echo("=" * 50)
    
    issues = []
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major == 3 and python_version.minor in [11, 12]:
        click.echo("✓ Python version: 3.{}.{}".format(python_version.minor, python_version.micro))
    else:
        click.echo(f"⚠ Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
        click.echo("  Recommended: 3.11 or 3.12")
        issues.append("Python version")
    
    # Check dependencies
    dependencies = [
        ("google-genai", "google.genai"),
        ("sounddevice", "sounddevice"),
        ("playwright", "playwright"),
        ("pyautogui", "pyautogui"),
    ]
    
    for package, module in dependencies:
        try:
            __import__(module)
            click.echo(f"✓ {package} installed")
        except ImportError:
            click.echo(f"✗ {package} not installed")
            issues.append(package)
    
    # Check configuration
    try:
        config = get_config()
        click.echo("✓ Configuration loaded")
        
        if config.engine.primary_engine == "gemini_live":
            try:
                config.get_gemini_api_key()
                click.echo("✓ Gemini API key configured")
            except ValueError:
                click.echo("✗ Gemini API key not configured")
                issues.append("Gemini API key")
    except Exception as e:
        click.echo(f"✗ Configuration error: {e}")
        issues.append("configuration")
    
    # Check audio devices
    try:
        from .speech import is_available
        if is_available():
            click.echo("✓ Audio devices available")
        else:
            click.echo("✗ Audio devices not available")
            issues.append("audio devices")
    except ImportError:
        click.echo("✗ sounddevice not installed")
        issues.append("sounddevice")
    
    # Summary
    click.echo("\n" + "=" * 50)
    if issues:
        click.echo(f"⚠ Found {len(issues)} issue(s):")
        for issue in issues:
            click.echo(f"  • {issue}")
    else:
        click.echo("✓ All checks passed! System is ready.")


@main.command()
@click.option('--category', '-c', help='Memory category to show')
def memory(category: Optional[str]):
    """Show long-term memory contents"""
    memory_data = load_memory()
    
    if category:
        if category in memory_data:
            click.echo(f"{category.upper()}:")
            click.echo("-" * 40)
            for key, entry in memory_data[category].items():
                value = entry.get("value") if isinstance(entry, dict) else entry
                updated = entry.get("updated", "N/A") if isinstance(entry, dict) else "N/A"
                click.echo(f"  {key}: {value} (updated: {updated})")
        else:
            click.echo(f"Category '{category}' not found")
    else:
        click.echo("Long-term Memory:")
        click.echo("=" * 50)
        
        for cat_name, items in memory_data.items():
            if items:
                click.echo(f"\n{cat_name.upper()}:")
                for key, entry in items.items():
                    value = entry.get("value") if isinstance(entry, dict) else entry
                    click.echo(f"  • {key}: {value}")


@main.command()
@click.argument('key')
@click.argument('value')
@click.option('--category', '-c', default='notes', help='Memory category')
def remember(key: str, value: str, category: str):
    """Store information in long-term memory"""
    result = remember_memory(key, value, category)
    click.echo(result)


@main.command()
@click.argument('key')
@click.option('--category', '-c', default='notes', help='Memory category')
def forget(key: str, category: str):
    """Remove information from long-term memory"""
    result = forget_memory(key, category)
    click.echo(result)


@main.command()
@click.option('--count', '-n', default=10, help='Number of recent messages to show')
def history(count: int):
    """Show conversation history"""
    conv_history = get_conversation_history()
    
    click.echo("Conversation History:")
    click.echo("=" * 50)
    click.echo(f"Session: {conv_history.session_id}")
    click.echo(f"Total messages: {len(conv_history.messages)}")
    click.echo()
    
    recent = list(conv_history.messages)[-count:]
    for msg in recent:
        role = msg.role.upper()
        content = msg.content[:100] + "..." if len(msg.content) > 100 else msg.content
        click.echo(f"[{msg.timestamp}] {role}: {content}")
        
        if msg.tool_calls:
            click.echo(f"  Tool calls: {len(msg.tool_calls)}")


@main.command()
@click.option('--path', '-p', type=click.Path(), help='Path to save conversation')
def save_history(path: Optional[str]):
    """Save conversation history to file"""
    try:
        save_path = Path(path) if path else None
        save_conversation(save_path)
        click.echo("✓ Conversation history saved")
    except Exception as e:
        click.echo(f"✗ Failed to save: {e}")


if __name__ == "__main__":
    main()
