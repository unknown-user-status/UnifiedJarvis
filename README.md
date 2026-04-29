# UnifiedJarvis

**OpenJarvis Framework + Jarvis-MK37 Voice Capabilities**

A unified AI assistant combining the modular architecture of OpenJarvis with the ultra-low latency voice capabilities of Jarvis-MK37.

## 🎯 Overview

UnifiedJarvis integrates two powerful AI assistant projects:
- **OpenJarvis**: Modular local-first AI framework from Stanford
- **Jarvis-MK37**: Real-time voice AI with Gemini Live API

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/unified-jarvis/UnifiedJarvis.git
cd UnifiedJarvis

# Install dependencies
pip install -e .

# Initialize configuration
unifiedjarvis init
```

### Usage

#### Quick Launch Options (Recommended)
```bash
# Modern Web UI Launcher (easiest)
modern_launcher.bat

# Simple Voice Mode (direct voice with sound)
simple_voice.bat

# HTML Launcher (visual menu)
html_launcher.bat

# Original Launcher
launcher.bat
```

#### Command Line
```bash
# Voice mode (Jarvis-MK37 style)
unifiedjarvis voice

# Text mode
unifiedjarvis ask "What is the capital of France?"

# List available tools
unifiedjarvis tools

# List available engines
unifiedjarvis engines

# System health check
unifiedjarvis doctor

# View configuration
unifiedjarvis config-info

# Use specific engine for voice mode
unifiedjarvis voice --engine ollama
unifiedjarvis voice --engine openai

# Memory commands
unifiedjarvis memory [--category]
unifiedjarvis remember <key> <value> [--category]
unifiedjarvis forget <key> [--category]
unifiedjarvis history [--count]
unifiedjarvis save-history [--path]

# Web UI
unifiedjarvis web [--host] [--port]

# Unified launcher (menu interface)
python unifiedjarvis_launcher.py

# Simple voice mode (direct)
python simple_voice.py --engine gemini_live
```

## 📋 Features

### Voice Capabilities (from Jarvis-MK37)
- ✅ Ultra-low latency voice interaction
- ✅ Google Gemini Live API integration
- ✅ Real-time audio processing
- ✅ Voice Activity Detection (VAD)
- ✅ Always-on standby mode
- ✅ Auto-calibration for different environments
- ✅ Cross-platform support
- ✅ Tool calling in voice mode
- ✅ Conversation memory

### Framework Features (from OpenJarvis)
- ✅ Modular architecture
- ✅ Multiple inference engines (Gemini Live, Ollama, OpenAI, Anthropic)
- ✅ Engine selection and fallback mechanism
- ✅ Extensible tool system
- ✅ Long-term memory with categories (identity, preferences, projects, etc.)
- ✅ Conversation history tracking
- ✅ Memory CLI commands (remember, forget, memory, history)
- ✅ Web UI with REST API
- ✅ Unified launcher with menu interface
- ✅ Research-grade evaluations - planned

## 🚀 Modern Launchers

UnifiedJarvis includes multiple modern launcher options for easy access:

### Modern Web UI Launcher (`modern_launcher.bat`)
- **Full web interface** with all features
- **Voice mode** with real-time interaction
- **Text mode** with chat interface
- **Memory management** with add/view/delete
- **Engine selection** and status monitoring
- **Tool management**
- **Real-time updates** via WebSocket
- **Best for:** Complete feature access in browser

### Simple Voice Mode (`simple_voice.bat`)
- **Direct voice interaction** with system TTS
- **Speech recognition** using Google Speech API
- **Text-to-speech** using pyttsx3
- **Multiple engine support** (Gemini Live, Ollama, OpenAI, Anthropic)
- **Simple and reliable** - no browser needed
- **Best for:** Quick voice conversations

### HTML Launcher (`html_launcher.bat`)
- **Visual menu** in browser
- **Instructions** for all launchers
- **Easy navigation** between options
- **Modern design** with gradients
- **Best for:** Visual overview and guidance

### Original Launcher (`launcher.bat`)
- **Terminal-based menu** interface
- **Access to all CLI commands**
- **Classic interface**
- **Best for:** Traditional CLI users

## 🔧 Configuration

Configuration is stored in `config/unified_config.json`:

```json
{
  "engine": {
    "primary_engine": "gemini_live",
    "gemini_api_key": "your-api-key-here",
    "gemini_model": "models/gemini-2.5-flash-native-audio-preview-12-2025",
    "ollama_base_url": "http://localhost:11434",
    "ollama_model": "llama3",
    "openai_api_key": "your-openai-key-here",
    "openai_model": "gpt-4",
    "anthropic_api_key": "your-anthropic-key-here",
    "anthropic_model": "claude-3-5-sonnet-20241022"
  },
  "voice": {
    "enabled": true,
    "sample_rate": 16000,
    "standby_mode": true,
    "auto_calibrate": true
  },
  "tools": {
    "jarvis_actions_enabled": true
  },
  "ui": {
    "primary_interface": "voice"
  }
}
```

## 🛠️ Development

### Project Structure

```
UnifiedJarvis/
├── src/unifiedjarvis/
│   ├── engine/          # Inference engines (Gemini Live, etc.)
│   ├── speech/          # Audio processing and VAD
│   ├── tools/           # Tool registry and actions
│   ├── config/          # Unified configuration system
│   ├── memory/          # Memory management (planned)
│   └── ui/              # User interfaces (planned)
├── config/              # Configuration files
├── tests/               # Test suite (planned)
└── README.md
```

### Adding New Tools

```python
from unifiedjarvis.tools import Tool, ToolMetadata, get_tool_registry

async def my_tool(param1: str) -> str:
    """My custom tool"""
    return f"Processed: {param1}"

metadata = ToolMetadata(
    name="my_tool",
    description="My custom tool description",
    parameters={
        "type": "OBJECT",
        "properties": {
            "param1": {"type": "STRING", "description": "Parameter 1"}
        },
        "required": ["param1"]
    }
)

tool = Tool(metadata, my_tool)
registry = get_tool_registry()
registry.register_tool(tool)
```

## 📊 Integration Status

### Phase 1: Foundation ✅ (Complete)
- ✅ Project structure created
- ✅ Unified configuration system
- ✅ Gemini Live engine integration
- ✅ Audio pipeline integration
- ✅ Basic tools integration
- ✅ CLI entry point

### Phase 2: Engine Integration ✅ (Complete)
- ✅ Complete Gemini Live integration testing
- ✅ Add Ollama engine support
- ✅ Add OpenAI engine support
- ✅ Add Anthropic engine support
- ✅ Implement engine selection logic
- ✅ Add engine fallback mechanism
- ✅ Complete voice interaction loop
- ✅ Add tool calling in voice mode

### Phase 3: Tools Integration ✅ (Complete)
- ✅ Port all Jarvis-MK37 actions
- ✅ Integrate OpenJarvis tools
- ✅ Tool validation
- ✅ Tool documentation

### Phase 4: Memory & UI ✅ (Complete)
- ✅ Integrate long-term memory system
- ✅ Integrate conversation history
- ✅ Add memory CLI commands
- ✅ Integrate memory with voice assistant
- ✅ Create unified launcher with menu interface
- ✅ Build web UI with REST API
- ✅ Add Windows batch launchers

### Phase 5: Testing & Polish (Planned)
- ⏳ Integration testing
- ⏳ Performance testing
- ⏳ Documentation
- ⏳ User guides

## 🤝 Contributing

This is an active integration project. Contributions welcome!

## 📄 License

Apache 2.0 (inheriting from OpenJarvis)

## 🙏 Acknowledgments

- **OpenJarvis**: Stanford Hazy Research & Scaling Intelligence Lab
- **Jarvis-MK37**: FatihMakes
- **Gemini API**: Google

## 📞 Support

For issues and questions:
- GitHub Issues: https://github.com/unified-jarvis/UnifiedJarvis/issues
- Documentation: https://unified-jarvis.github.io/docs/

---

**Version**: 0.4.0 (Phase 4 - UI Implementation Complete)
**Status**: Active Development
