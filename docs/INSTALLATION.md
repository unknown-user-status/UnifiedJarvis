# UnifiedJarvis Installation Guide

This guide will help you install and set up UnifiedJarvis on your system.

## Prerequisites

### System Requirements
- **Operating System**: Windows 10+, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **Python**: 3.11 or 3.12 (3.14 is not supported)
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 2GB free space for installation
- **Microphone**: Required for voice mode
- **Speakers/Headphones**: Required for voice mode

### API Keys (Optional but Recommended)
UnifiedJarvis supports multiple inference engines. You'll need API keys for cloud engines:

- **Gemini Live**: Google Cloud Console (free tier available)
- **OpenAI**: OpenAI Platform (paid)
- **Anthropic**: Anthropic Console (paid)

For local inference with Ollama, no API key is required.

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/unified-jarvis/UnifiedJarvis.git
cd UnifiedJarvis
```

### 2. Create a Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

#### Core Installation
```bash
pip install -e .
```

This installs all core dependencies required for basic functionality.

#### Optional Dependencies

**For Web UI:**
```bash
pip install -e ".[server]"
```

**For Cloud Engines:**
```bash
pip install -e ".[inference-cloud]"
```

**For FAISS Memory:**
```bash
pip install -e ".[memory-faiss]"
```

**For ColBERT Memory:**
```bash
pip install -e ".[memory-colbert]"
```

**For Development:**
```bash
pip install -e ".[dev]"
```

**For All Optional Features:**
```bash
pip install -e ".[server,inference-cloud,memory-faiss,memory-colbert,dev]"
```

### 4. Initialize Configuration

```bash
unifiedjarvis init
```

This creates the default configuration file at `config/unified_config.json`.

### 5. Configure API Keys (Optional)

Edit `config/unified_config.json` to add your API keys:

```json
{
  "engine": {
    "primary_engine": "gemini_live",
    "gemini_api_key": "your-gemini-api-key-here",
    "gemini_model": "models/gemini-2.5-flash-native-audio-preview-12-2025",
    "openai_api_key": "your-openai-api-key-here",
    "anthropic_api_key": "your-anthropic-api-key-here"
  }
}
```

#### Getting a Gemini API Key
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the Gemini API
4. Create an API key in the credentials section
5. Copy the API key to your configuration

#### Getting an OpenAI API Key
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Go to API Keys section
4. Create a new API key
5. Copy the API key to your configuration

#### Getting an Anthropic API Key
1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Go to API Keys section
4. Create a new API key
5. Copy the API key to your configuration

### 6. Verify Installation

Run the system health check:

```bash
unifiedjarvis doctor
```

This will check:
- Python version
- Required dependencies
- Configuration validity
- API key configuration (if using cloud engines)
- Audio device availability (for voice mode)

Expected output:
```
🔍 UnifiedJarvis System Check
==================================================
✓ Python version: 3.12.0
✓ google-genai installed
✓ sounddevice installed
✓ playwright installed
✓ pyautogui installed
✓ Configuration loaded
✓ Gemini API key configured
✓ Audio devices available

==================================================
✓ All checks passed! System is ready.
```

## Windows-Specific Setup

### Using Batch Launchers

UnifiedJarvis includes Windows batch launchers for easy access:

**Unified Launcher (Menu Interface):**
```batch
launcher.bat
```

**Web UI:**
```batch
web-ui.bat
```

These launchers automatically:
- Activate the virtual environment
- Install missing dependencies
- Start the appropriate mode
- Clean up on exit

### Audio Device Configuration

On Windows, you may need to configure audio devices if the default ones don't work:

Edit `config/unified_config.json`:

```json
{
  "voice": {
    "input_device": "Your Microphone Name",
    "output_device": "Your Speaker Name"
  }
}
```

To list available audio devices, run:
```bash
python -c "import sounddevice; print(sounddevice.query_devices())"
```

## macOS/Linux Setup

### Audio Permissions

On macOS, you may need to grant microphone permissions:
1. Go to System Preferences > Security & Privacy > Privacy
2. Select Microphone from the left sidebar
3. Allow Python or Terminal to access the microphone

### ALSA Configuration (Linux)

On Linux, you may need to configure ALSA for audio:

```bash
# Install ALSA utilities
sudo apt-get install alsa-utils

# Test microphone
arecord -l

# Test speakers
aplay -l
```

## Ollama Setup (Local Inference)

If you want to use Ollama for local inference:

### 1. Install Ollama

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
Download from [ollama.com](https://ollama.com/download)

### 2. Start Ollama

```bash
ollama serve
```

### 3. Pull a Model

```bash
ollama pull qwen3:8b
```

### 4. Configure UnifiedJarvis

Edit `config/unified_config.json`:

```json
{
  "engine": {
    "primary_engine": "ollama",
    "ollama_base_url": "http://localhost:11434",
    "ollama_model": "qwen3:8b"
  }
}
```

## Troubleshooting

### Python Version Error
```
Error: Python 3.11 or 3.12 is required
```
**Solution**: Install Python 3.11 or 3.12 from [python.org](https://python.org)

### Missing Dependencies
```
Error: Module 'xxx' not found
```
**Solution**: Reinstall with the appropriate optional dependencies:
```bash
pip install -e ".[server,inference-cloud]"
```

### Audio Device Error
```
Error: No audio devices available
```
**Solution**: 
- Check that your microphone is connected
- Verify system audio permissions
- Try a different audio device

### API Key Error
```
Error: API key not configured
```
**Solution**: Add the API key to `config/unified_config.json`

### Port Already in Use (Web UI)
```
Error: Port 8000 already in use
```
**Solution**: Use a different port:
```bash
unifiedjarvis web --port 8080
```

## Next Steps

After successful installation:

1. **Quick Start**: See [QUICKSTART.md](QUICKSTART.md) for basic usage
2. **User Guide**: See [USER_GUIDE.md](USER_GUIDE.md) for detailed usage
3. **Configuration**: See [CONFIGURATION.md](CONFIGURATION.md) for configuration options

## Uninstallation

To uninstall UnifiedJarvis:

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf venv  # macOS/Linux
rmdir /s venv  # Windows

# Remove configuration (optional)
rm -rf ~/.unifiedjarvis  # macOS/Linux
rmdir /s %USERPROFILE%\.unifiedjarvis  # Windows

# Remove cloned repository
cd ..
rm -rf UnifiedJarvis  # macOS/Linux
rmdir /s UnifiedJarvis  # Windows
```

## Support

For installation issues:
- Check the [troubleshooting section](#troubleshooting)
- Search [GitHub Issues](https://github.com/unified-jarvis/UnifiedJarvis/issues)
- Create a new issue with:
  - Operating system and version
  - Python version
  - Error message
  - Steps to reproduce
