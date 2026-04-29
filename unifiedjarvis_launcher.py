"""
UnifiedJarvis Launcher

Provides a unified menu-based interface to access different modes:
- Voice mode
- Text mode (CLI)
- Memory management
- Engine status
- System diagnostics
"""

import sys
import asyncio
from pathlib import Path


def print_header():
    """Print the UnifiedJarvis header"""
    print("\n" + "=" * 60)
    print("  🤖 UnifiedJarvis")
    print("  OpenJarvis Framework + Jarvis-MK37 Voice Capabilities")
    print("=" * 60)


def print_menu():
    """Print the main menu"""
    print("\nMain Menu:")
    print("-" * 60)
    print("  1. Voice Mode (Jarvis-MK37 style)")
    print("  2. Text Mode (Ask questions)")
    print("  3. Memory Management")
    print("  4. Engine Status")
    print("  5. System Diagnostics")
    print("  6. Configuration Info")
    print("  7. Available Tools")
    print("  0. Exit")
    print("-" * 60)


def memory_menu():
    """Memory management submenu"""
    from unifiedjarvis.memory import load_memory, remember, forget
    
    while True:
        print("\nMemory Management:")
        print("-" * 60)
        print("  1. View all memory")
        print("  2. View specific category")
        print("  3. Remember something")
        print("  4. Forget something")
        print("  5. View conversation history")
        print("  0. Back to main menu")
        print("-" * 60)
        
        choice = input("\nSelect option: ").strip()
        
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
            from unifiedjarvis.memory import get_conversation_history
            history = get_conversation_history()
            print(f"\nSession: {history.session_id}")
            print(f"Total messages: {len(history.messages)}")
            for msg in list(history.messages)[-10:]:
                role = msg.role.upper()
                content = msg.content[:80] + "..." if len(msg.content) > 80 else msg.content
                print(f"[{msg.timestamp}] {role}: {content}")
        else:
            print("Invalid option")


async def voice_mode():
    """Launch voice mode"""
    from unifiedjarvis.speech.assistant import main as voice_main
    
    print("\n🎙️  Starting Voice Mode...")
    print("Press Ctrl+C to exit\n")
    
    try:
        await voice_main()
    except KeyboardInterrupt:
        print("\n👋 Voice mode stopped")


async def text_mode():
    """Launch text mode"""
    from unifiedjarvis.cli import ask
    
    print("\n📝 Text Mode")
    print("Type 'exit' to return to menu\n")
    
    while True:
        question = input("Your question: ").strip()
        
        if question.lower() == "exit":
            break
        elif question:
            try:
                # Call the ask command
                await ask(question, engine=None)
            except Exception as e:
                print(f"Error: {e}")


def engine_status():
    """Show engine status"""
    from unifiedjarvis.engine import get_engine_manager
    
    print("\nEngine Status:")
    print("-" * 60)
    
    try:
        manager = get_engine_manager()
        available = manager.list_available_engines()
        all_engines = manager.list_all_engines()
        
        for engine_name in all_engines:
            status = manager.get_engine_info(engine_name)
            available_str = "✓" if status.get("available") else "✗"
            engine_type = status.get("type", "unknown")
            description = status.get("description", "No description")
            
            print(f"\n{available_str} {engine_name}")
            print(f"  Type: {engine_type}")
            print(f"  Description: {description}")
            
            if status.get("model"):
                print(f"  Model: {status['model']}")
        
        print("\n" + "-" * 60)
        print(f"Available engines: {', '.join(available)}")
        print(f"Primary engine: {manager._primary_engine}")
        
    except Exception as e:
        print(f"Error getting engine info: {e}")


def system_diagnostics():
    """Run system diagnostics"""
    from unifiedjarvis.cli import doctor
    
    print("\n🔍 Running System Diagnostics...")
    doctor()


def config_info():
    """Show configuration info"""
    from unifiedjarvis.cli import config_info
    
    print("\n📋 Configuration Info:")
    config_info(format="text")


def available_tools():
    """Show available tools"""
    from unifiedjarvis.cli import tools
    
    print("\n🔧 Available Tools:")
    tools()


def main():
    """Main launcher loop"""
    print_header()
    
    while True:
        print_menu()
        choice = input("\nSelect option: ").strip()
        
        if choice == "0":
            print("\n👋 Goodbye!")
            sys.exit(0)
        elif choice == "1":
            asyncio.run(voice_mode())
        elif choice == "2":
            asyncio.run(text_mode())
        elif choice == "3":
            memory_menu()
        elif choice == "4":
            engine_status()
        elif choice == "5":
            system_diagnostics()
        elif choice == "6":
            config_info()
        elif choice == "7":
            available_tools()
        else:
            print("Invalid option. Please try again.")
        
        print_header()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
