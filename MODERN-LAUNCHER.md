# Modern Launcher for UnifiedJarvis

Simple, reliable launchers for UnifiedJarvis with working voice mode and web UI.

## Quick Start

### Option 1: Web UI Launcher (Recommended)
Double-click `modern_launcher.bat` to start the web-based interface.

### Option 2: Simple Voice Mode
Double-click `simple_voice.bat` for direct voice interaction with sound output.

### Option 3: Original Launcher
Double-click `launcher.bat` for the original menu-based launcher.

## Features

### Web UI Launcher (`modern_launcher.bat`)
- **Modern web interface** in your browser
- **All functionality** accessible via web UI
- **Voice mode** with real-time interaction
- **Text mode** with chat interface
- **Memory management** with add/view/delete
- **Engine selection** and status
- **Tool management**
- **Real-time updates** via WebSocket

### Simple Voice Mode (`simple_voice.bat`)
- **Direct voice interaction** with sound output
- **Speech recognition** using Google Speech API
- **Text-to-speech** using pyttsx3
- **Multiple engine support** (Gemini Live, Ollama, OpenAI, Anthropic)
- **Simple and reliable** - no complex setup
- **Works offline** for speech recognition (requires internet for AI)

## Usage

### Web UI Launcher
```batch
modern_launcher.bat
```
This will:
1. Start the web server at http://127.0.0.1:8000
2. Open your browser automatically
3. Provide full access to all UnifiedJarvis features

### Simple Voice Mode
```batch
simple_voice.bat
```
This will:
1. Start voice mode with sound output
2. Listen for your voice input
3. Speak responses back to you
4. Continue until you say "exit" or press Ctrl+C

### Command Line Options
```batch
# Voice mode with specific engine
python simple_voice.py --engine gemini_live
python simple_voice.py --engine ollama
python simple_voice.py --engine openai
python simple_voice.py --engine anthropic
```

## Dependencies

The following dependencies are included in `pyproject.toml`:
- `speechrecognition>=3.10` - Speech recognition
- `pyttsx3>=2.90` - Text-to-speech

If you need to install them manually:
```bash
pip install speechrecognition pyttsx3
```

## Troubleshooting

### No Sound Output
1. Check your system volume
2. Make sure your speakers are connected
3. Verify pyttsx3 is working by running: `python -c "import pyttsx3; e = pyttsx3.init(); e.say('test'); e.runAndWait()"`

### Voice Not Recognized
1. Check your microphone is connected
2. Allow microphone access when prompted
3. Speak clearly and loudly enough
4. Try in a quieter environment

### Web UI Not Opening
1. Check if port 8000 is already in use
2. Try stopping other web servers
3. Check your firewall settings

### Engine Not Available
1. Check your API keys in `config/unified_config.json`
2. Verify you have internet connection for cloud engines
3. For Ollama, make sure Ollama is running locally

## Comparison with Original Launcher

| Feature | Modern Launcher | Simple Voice | Original Launcher |
|---------|---------------|--------------|-------------------|
| Interface | Web browser | Terminal | Terminal menu |
| Voice Mode | Yes (web) | Yes (direct) | Yes (web) |
| Text Mode | Yes | No | Yes |
| Memory UI | Yes | No | Yes |
| Engine UI | Yes | No | Yes |
| Tools UI | Yes | No | Yes |
| Sound Output | Browser-based | System TTS | Browser-based |
| Ease of Use | High | High | Medium |

## Tips

### For Best Voice Experience
1. Use a good quality microphone
2. Speak in a quiet environment
3. Speak clearly and at a normal pace
4. Allow a brief pause after speaking

### For Web UI
1. Use Chrome or Firefox for best experience
2. Allow microphone access when prompted
3. Keep the tab open while using voice mode
4. Refresh the page if it becomes unresponsive

### For Simple Voice Mode
1. This is the most reliable voice mode
2. Works without browser
3. Direct system TTS for sound output
4. Simple and straightforward

## Development

To modify the launchers:
- `modern_launcher.bat` - Web UI launcher
- `simple_voice.py` - Voice mode implementation
- `simple_voice.bat` - Voice mode launcher

## Support

For issues or questions:
1. Check the main README.md
2. Run `unifiedjarvis doctor` for diagnostics
3. Check `config/unified_config.json` for settings
