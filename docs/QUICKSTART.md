# UnifiedJarvis Quick Start Guide

Get started with UnifiedJarvis in 5 minutes.

## What You'll Learn

- How to start voice mode
- How to use text mode
- How to manage memory
- How to check engine status
- How to use the web UI

## Prerequisites

Make sure you've completed the [Installation Guide](INSTALLATION.md) first.

## 1. Verify Installation

Run the health check:

```bash
unifiedjarvis doctor
```

You should see all checks pass.

## 2. Start Voice Mode

Voice mode provides hands-free interaction using your microphone.

### Using CLI

```bash
unifiedjarvis voice
```

### Using the Launcher

```bash
python unifiedjarvis_launcher.py
# Then select option 1
```

### What to Expect

1. **Initialization**: The assistant will calibrate your microphone
2. **Listening**: It will listen for your voice
3. **Interaction**: Speak naturally to interact
4. **Response**: The assistant will respond (text output for now)

### Voice Commands

- **Normal conversation**: Just speak naturally
- **Shutdown**: Say "shutdown" to exit

### Tips

- Speak clearly and at a normal volume
- Wait for the "Listening..." prompt before speaking
- The assistant will detect when you stop speaking automatically

## 3. Use Text Mode

Text mode lets you ask questions via the command line.

```bash
unifiedjarvis ask "What is the capital of France?"
```

### Using Different Engines

```bash
# Use Ollama (local)
unifiedjarvis ask "What is AI?" --engine ollama

# Use OpenAI
unifiedjarvis ask "Explain quantum computing" --engine openai
```

## 4. Manage Memory

UnifiedJarvis remembers information about you across conversations.

### View Memory

```bash
# View all memory
unifiedjarvis memory

# View specific category
unifiedjarvis memory --category preferences
```

### Remember Something

```bash
# Remember your name
unifiedjarvis remember "name" "John Doe"

# Remember a preference
unifiedjarvis remember "favorite_color" "blue" --category preferences

# Remember a project
unifiedjarvis remember "current_project" "UnifiedJarvis" --category projects
```

### Forget Something

```bash
# Remove from memory
unifiedjarvis forget "old_note"
```

### Memory Categories

- `identity`: Personal information (name, age, city, job, etc.)
- `preferences`: Your preferences and settings
- `projects`: Active projects and goals
- `relationships`: People in your life
- `wishes`: Plans, wants, and wishes
- `notes`: General notes and information

## 5. Check Engine Status

See which engines are available:

```bash
unifiedjarvis engines
```

Example output:
```
Engine Status:
==================================================

✓ gemini_live
  Type: cloud
  Description: Google Gemini Live API with ultra-low latency voice
  Model: models/gemini-2.5-flash-native-audio-preview-12-2025

✗ ollama
  Type: local
  Description: Local inference using Ollama
  Error: Ollama not running

==================================================
Available engines: gemini_live
Primary engine: gemini_live
```

## 6. View Conversation History

See your recent conversation:

```bash
unifiedjarvis history
```

### Save Conversation

```bash
# Save to default location
unifiedjarvis save-history

# Save to specific location
unifiedjarvis save-history --path /path/to/save.json
```

## 7. Use the Web UI

The web UI provides a graphical interface for all operations.

### Start Web Server

```bash
unifiedjarvis web
```

Or use the batch launcher (Windows):
```batch
web-ui.bat
```

### Access Web UI

Open your browser to: `http://localhost:8000`

### Web UI Features

- **Text Mode**: Ask questions via web interface
- **Engine Status**: View available engines
- **Memory Management**: View and edit memory
- **Conversation History**: See recent conversations

### Custom Port

```bash
unifiedjarvis web --port 8080
```

## 8. Use the Unified Launcher

The launcher provides a menu interface to all features.

```bash
python unifiedjarvis_launcher.py
```

Or use the batch launcher (Windows):
```batch
launcher.bat
```

### Menu Options

1. **Voice Mode** - Start voice interaction
2. **Text Mode** - Ask questions via CLI
3. **Memory Management** - View/edit memory
4. **Engine Status** - Check engine availability
5. **System Diagnostics** - Run health check
6. **Configuration Info** - View current config
7. **Available Tools** - List available tools
0. **Exit** - Exit launcher

## Common Workflows

### Workflow 1: Daily Assistant

1. Start voice mode: `unifiedjarvis voice`
2. Have a conversation
3. Assistant remembers context
4. Exit with "shutdown"

### Workflow 2: Research Assistant

1. Start text mode: `unifiedjarvis ask "Explain..." --engine openai`
2. Get detailed responses
3. Remember important points: `unifiedjarvis remember "key" "value"`
4. Review memory: `unifiedjarvis memory`

### Workflow 3: Memory Management

1. Review current memory: `unifiedjarvis memory`
2. Add new information: `unifiedjarvis remember "key" "value"`
3. Remove outdated info: `unifiedjarvis forget "old_key"`
4. Use web UI for visual management: `unifiedjarvis web`

### Workflow 4: Engine Testing

1. Check engine status: `unifiedjarvis engines`
2. Test each engine: `unifiedjarvis ask "test" --engine <engine>`
3. Compare responses
4. Set preferred engine in config

## Tips and Best Practices

### Voice Mode
- Use in a quiet environment for best results
- Speak clearly at a normal pace
- The assistant automatically detects when you stop speaking
- Use "shutdown" to exit cleanly

### Memory
- Use meaningful keys for easy retrieval
- Organize information into appropriate categories
- Review memory periodically to keep it relevant
- Memory is limited to ~2,200 characters total

### Engine Selection
- Use Gemini Live for voice interaction (lowest latency)
- Use Ollama for local, private inference
- Use OpenAI/Anthropic for advanced reasoning
- Configure fallback engine for reliability

### Configuration
- Keep API keys secure
- Use environment variables for sensitive data
- Backup your configuration file
- Test configuration changes before deploying

## Next Steps

- **User Guide**: See [USER_GUIDE.md](USER_GUIDE.md) for detailed usage
- **Configuration**: See [CONFIGURATION.md](CONFIGURATION.md) for all options
- **API Reference**: See [API_REFERENCE.md](API_REFERENCE.md) for API documentation

## Troubleshooting

### Voice Mode Not Working
- Check microphone permissions
- Verify audio device is connected
- Run `unifiedjarvis doctor` to check audio devices

### Engine Not Available
- Check API key configuration
- Verify engine is running (for Ollama)
- Check internet connection (for cloud engines)

### Memory Not Saving
- Check write permissions
- Verify storage path exists
- Check available disk space

### Web UI Not Loading
- Check if port is already in use
- Try a different port: `unifiedjarvis web --port 8080`
- Verify FastAPI is installed: `pip install fastapi uvicorn`

## Getting Help

- **Documentation**: Check other docs in the `docs/` directory
- **GitHub Issues**: Search [issues](https://github.com/unified-jarvis/UnifiedJarvis/issues)
- **Create Issue**: Include error messages and steps to reproduce

## Examples

### Example 1: Personal Assistant

```bash
# Start voice mode
unifiedjarvis voice

# During conversation:
# You: "Remember that I prefer dark mode"
# Assistant: "Remembered: preferences/dark_mode = true"

# Later:
# You: "What are my preferences?"
# Assistant: "You prefer dark mode..."
```

### Example 2: Project Tracking

```bash
# Add project
unifiedjarvis remember "website_project" "Build personal website" --category projects

# Add related notes
unifiedjarvis remember "website_tech" "React and Node.js" --category notes

# View projects
unifiedjarvis memory --category projects
```

### Example 3: Engine Comparison

```bash
# Test with Gemini
unifiedjarvis ask "What is AI?" --engine gemini_live

# Test with Ollama
unifiedjarvis ask "What is AI?" --engine ollama

# Test with OpenAI
unifiedjarvis ask "What is AI?" --engine openai

# Compare responses and choose preferred engine
```

Congratulations! You're now ready to use UnifiedJarvis.
