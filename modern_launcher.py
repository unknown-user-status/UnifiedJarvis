"""
Modern Web Launcher for UnifiedJarvis

Simple, reliable web-based launcher that works in browser
"""

import webbrowser
import threading
import time
import sys
import subprocess
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import socket
import os


class ModernLauncher:
    """Modern web-based launcher"""
    
    def __init__(self):
        self.port = 8080
        self.server = None
        self.base_dir = Path(__file__).parent
        self.venv_python = self._find_venv_python()
    
    def _find_venv_python(self):
        """Find virtual environment Python"""
        base_dir = Path(__file__).parent
        
        for venv_name in ["venv", ".venv"]:
            venv_path = base_dir / venv_name
            if venv_path.exists():
                if os.name == "nt":  # Windows
                    return str(venv_path / "Scripts" / "python.exe")
                else:
                    return str(venv_path / "bin" / "python")
        
        return sys.executable
    
    def _get_available_port(self):
        """Find an available port"""
        for port in range(8080, 8100):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('localhost', port))
                    return port
            except OSError:
                continue
        return 8080
    
    def _create_launcher_html(self):
        """Create modern launcher HTML"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UnifiedJarvis Launcher</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
        }
        .container {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 40px;
            max-width: 600px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        }
        h1 {
            font-size: 3em;
            margin-bottom: 10px;
            text-align: center;
        }
        .subtitle {
            text-align: center;
            opacity: 0.9;
            margin-bottom: 30px;
        }
        .button-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-bottom: 20px;
        }
        .button {
            background: rgba(255, 255, 255, 0.2);
            border: 2px solid rgba(255, 255, 255, 0.3);
            color: white;
            padding: 20px;
            border-radius: 12px;
            font-size: 1.1em;
            cursor: pointer;
            transition: all 0.3s ease;
            text-align: center;
            text-decoration: none;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 10px;
        }
        .button:hover {
            background: rgba(255, 255, 255, 0.3);
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        }
        .button .icon {
            font-size: 2em;
        }
        .button .label {
            font-weight: 600;
        }
        .button .description {
            font-size: 0.8em;
            opacity: 0.8;
        }
        .status {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            padding: 15px;
            margin-top: 20px;
            font-size: 0.9em;
        }
        .status-item {
            display: flex;
            justify-content: space-between;
            margin: 5px 0;
        }
        .status-item .label { opacity: 0.8; }
        .status-item .value { font-weight: 600; }
        .status-item .ok { color: #4ecca3; }
        .status-item .error { color: #e94560; }
        .status-item .warning { color: #f9ca24; }
        .footer {
            text-align: center;
            margin-top: 20px;
            opacity: 0.7;
            font-size: 0.8em;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 UnifiedJarvis</h1>
        <p class="subtitle">AI Assistant with Voice & Text Modes</p>
        
        <div class="button-grid">
            <a href="/voice" class="button">
                <span class="icon">🎙️</span>
                <span class="label">Voice Mode</span>
                <span class="description">Talk to Jarvis</span>
            </a>
            <a href="/text" class="button">
                <span class="icon">💬</span>
                <span class="label">Text Mode</span>
                <span class="description">Chat interface</span>
            </a>
            <a href="/memory" class="button">
                <span class="icon">🧠</span>
                <span class="label">Memory</span>
                <span class="description">Manage information</span>
            </a>
            <a href="/engines" class="button">
                <span class="icon">⚙️</span>
                <span class="label">Engines</span>
                <span class="description">AI engines</span>
            </a>
            <a href="/tools" class="button">
                <span class="icon">🔧</span>
                <span class="label">Tools</span>
                <span class="description">Actions & tools</span>
            </a>
            <a href="/settings" class="button">
                <span class="icon">⚙️</span>
                <span class="label">Settings</span>
                <span class="description">Configuration</span>
            </a>
        </div>
        
        <div class="status">
            <div class="status-item">
                <span class="label">Status:</span>
                <span class="value ok">Ready</span>
            </div>
            <div class="status-item">
                <span class="label">Version:</span>
                <span class="value">0.4.0</span>
            </div>
            <div class="status-item">
                <span class="label">Mode:</span>
                <span class="value">Web Launcher</span>
            </div>
        </div>
        
        <div class="footer">
            <p>Double-click any button to start</p>
        </div>
    </div>
</body>
</html>"""
    
    def _start_server(self):
        """Start the web server"""
        self.port = self._get_available_port()
        
        class Handler(SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(self.base_dir), **kwargs)
            
            def do_GET(self):
                path = self.path
                
                # Serve launcher HTML for root
                if path == "/" or path == "":
                    self.send_response(200, "text/html", self._create_launcher_html())
                    return
                
                # Handle different routes
                if path == "/voice":
                    self._start_voice_mode()
                elif path == "/text":
                    self._start_text_mode()
                elif path == "/memory":
                    self._show_memory()
                elif path == "/engines":
                    self._show_engines()
                elif path == "/tools":
                    self._show_tools()
                elif path == "/settings":
                    self._show_settings()
                else:
                    self.send_error(404, "Page not found")
            
            def _start_voice_mode(self):
                """Start voice mode"""
                self.send_response(200, "text/html", self._create_voice_page())
            
            def _start_text_mode(self):
                """Start text mode"""
                self.send_response(200, "text/html", self._create_text_page())
            
            def _show_memory(self):
                """Show memory page"""
                self.send_response(200, "text/html", self._create_memory_page())
            
            def _show_engines(self):
                """Show engines page"""
                self.send_response(200, "text/html", self._create_engines_page())
            
            def _show_tools(self):
                """Show tools page"""
                self.send_response(200, "text/html", self._create_tools_page())
            
            def _show_settings(self):
                """Show settings page"""
                self.send_response(200, "text/html", self._create_settings_page())
            
            def _create_voice_page(self):
                """Create voice mode page"""
                return """<!DOCTYPE html>
<html>
<head>
    <title>Voice Mode</title>
    <style>
        body { font-family: Arial, sans-serif; background: #1a1a2e; color: white; padding: 20px; }
        h1 { color: #4ecca3; }
        .back { color: #888; text-decoration: none; display: inline-block; margin-bottom: 20px; }
        .content { background: #16213e; padding: 30px; border-radius: 15px; }
        .instructions { background: #0f3460; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .start-btn { background: #4ecca3; color: #1a1a2e; border: none; padding: 15px 30px; border-radius: 8px; font-size: 1.2em; cursor: pointer; }
        .start-btn:hover { background: #45b393; }
    </style>
</head>
<body>
    <a href="/" class="back">← Back to Launcher</a>
    <h1>🎙️ Voice Mode</h1>
    <div class="content">
        <div class="instructions">
            <h3>Instructions:</h3>
            <ol>
                <li>Click "Start Voice Mode" below</li>
li>Allow microphone access when prompted</li>
                <li>Speak clearly into your microphone</li>
                <li>The assistant will respond via text and voice</li>
                <li>Press Ctrl+C to stop</li>
            </ol>
        </div>
        <button class="start-btn" onclick="startVoice()">🎙️ Start Voice Mode</button>
        <p id="status" style="margin-top: 20px;">Ready to start</p>
    </div>
    <script>
        function startVoice() {
            document.getElementById('status').textContent = 'Starting voice mode...';
            // This would normally start the voice mode
            // For now, show a message
            setTimeout(() => {
                document.getElementById('status').textContent = 'Voice mode started (implementation in progress)';
            }, 1000);
        }
    </script>
</body>
</html>"""
            
            def _create_text_page(self):
                """Create text mode page"""
                return """<!DOCTYPE html>
<html>
<head>
    <title>Text Mode</title>
    <style>
        body { font-family: Arial, sans-serif; background: #1a1a2e; color: white; padding: 20px; }
        h1 { color: #4ecca3; }
        .back { color: #888; text-decoration: none; display: inline-block; margin-bottom: 20px; }
        .content { background: #16213e; padding: 30px; border-radius: 15px; }
        .chat-container { background: #0f3460; padding: 20px; border-radius: 10px; min-height: 400px; margin-bottom: 20px; }
        .input-area { display: flex; gap: 10px; }
        input { flex: 1; padding: 12px; border-radius: 8px; border: none; background: #1a1a2e; color: white; font-size: 1em; }
        button { background: #4ecca3; color: #1a1a2e; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; font-size: 1em; }
        button:hover { background: #45b393; }
        .message { padding: 10px; margin: 10px 0; border-radius: 8px; }
        .user { background: #667eea; }
        .assistant { background: #2a2a4a; }
    </style>
</head>
<body>
    <a href="/" class="back">← Back to Launcher</a>
    <h1>💬 Text Mode</h1>
    <div class="content">
        <div class="chat-container" id="chat">
            <div class="message assistant">Hello! I'm your AI assistant. How can I help you today?</div>
        </div>
        <div class="input-area">
            <input type="text" id="userInput" placeholder="Type your message..." onkeypress="if(event.key==='Enter')sendMessage()">
            <button onclick="sendMessage()">Send</button>
        </div>
    </div>
    <script>
        function sendMessage() {
            const input = document.getElementById('userInput');
            const chat = document.getElementById('chat');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Add user message
            chat.innerHTML += '<div class="message user">' + message + '</div>';
            input.value = '';
            
            // Simulate AI response
            setTimeout(() => {
                chat.innerHTML += '<div class="message assistant">This is a demo response. Full text mode coming soon!</div>';
                chat.scrollTop = chat.scrollHeight;
            }, 500);
        }
    </script>
</body>
</html>"""
            
            def _create_memory_page(self):
                """Create memory page"""
                return """<!DOCTYPE html>
<html>
<head>
    <title>Memory Management</title>
    <style>
        body { font-family: Arial, sans-serif; background: #1a1a2e; color: white; padding: 20px; }
        h1 { color: #4ecca3; }
        .back { color: #888; text-decoration: none; display: inline-block; margin-bottom: 20px; }
        .content { background: #16213e; padding: 30px; border-radius: 15px; }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 5px; }
        input, select { width: 100%; padding: 10px; border-radius: 8px; border: 1px solid #2a2a4a; background: #0f3460; color: white; font-size: 1em; }
        button { background: #4ecca3; color: #1a1a2e; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }
        button:hover { background: #45b393; }
    </style>
</head>
<body>
    <a href="/" class="back">← Back to Launcher</a>
    <h1>🧠 Memory Management</h1>
    <div class="content">
        <h3>Add Memory</h3>
        <div class="form-group">
            <label>Key:</label>
            <input type="text" id="memKey" placeholder="Enter key">
            <label>Value:</label>
            <input type="text" id="memValue" placeholder="Enter value">
            <label>Category:</label>
            <select id="memCategory">
                <option value="notes">Notes</option>
                <option value="identity">Identity</option>
                <option value="preferences"> Preferences</option>
                <option value="projects">Projects</option>
                <option value="relationships"> Relationships</option>
                <option value="wishes">Wishes</option>
            </select>
            <button onclick="addMemory()">Add Memory</button>
        </div>
        <p id="status"></p>
    </div>
    <script>
        function addMemory() {
            const key = document.getElementById('memKey').value;
            const value = document.getElementById('memValue').value;
            const category = document.getElementById('memCategory').value;
            const status = document.getElementById('status');
            
            if (!key || !value) {
                status.textContent = 'Please enter both key and value';
                return;
            }
            
            status.textContent = 'Adding memory...';
            
            // This would normally call the API
            setTimeout(() => {
                status.textContent = 'Memory added: ' + category + '/' + key + ' = ' + value;
                document.getElementById('memKey').value = '';
                document.getElementById('memValue').value = '';
            }, 500);
        }
    </script>
</body>
</html>"""
            
            def _create_engines_page(self):
                """Create engines page"""
                return """<!DOCTYPE html>
<html>
<head>
    <title>Engine Management</title>
    <style>
        body { fontfamily: Arial, sans-serif; background: #1a1a2e; color: white; padding: 20px; }
        h1 { color: #4ecca3; }
        .back { color: #888; text-decoration: none; display: inline-block; margin-bottom: 20px; }
        .content { background: #16213e; padding: 30px; border-radius: 15px; }
        .engine { background: #0f3460; padding: 15px; border-radius: 10px; margin: 10px 0; }
        .engine.available { border-left: 3px solid #4ecca3; }
        .engine.unavailable { border-left: 3px solid #e94560; }
        .status { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 0.8em; }
        .status.ok { background: #4ecca3; color: #1a1a2e; }
        .status.error { background: #e94560; color: white; }
        .refresh-btn { background: #4ecca3; color: #1a1a2e; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; }
    </style>
</head>
<body>
    <a href="/" class="back">← Back to Launcher</a>
    <h1>⚙️ Engine Management</h1>
    <div class="content">
        <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Status</button>
        <div id="engines">
            <div class="engine available">
                <span class="status ok">✓</span>
                <strong>gemini_live</strong>
                <p>Google Gemini Live API with ultra-low latency voice</p>
            </div>
            <div class="engine unavailable">
                <span class="status error">✗</span>
                <strong>ollama</strong>
                <p>Local inference using Ollama</p>
            </div>
            <div class="engine unavailable">
                <span class="status error">✗</span>
                <strong>openai</strong>
                <p>OpenAI GPT models via API</p>
            </div>
            <div class="engine unavailable">
                <span class="status error">✗</span>
                <strong>anthropic</strong>
                <p>Anthropic Claude models via API</p>
            </div>
        </div>
    </div>
</body>
</html>"""
            
            def _create_tools_page(self):
                """Create tools page"""
                return """<!DOCTYPE html>
<html>
<head>
    <title>Tools & Actions</title>
    <style>
        body { font-family: Arial, sans-serif; background: #1a1a2e; color: white; padding: 20px; }
        h1 { color: #4ecca3; }
        .back { color: #888; text-decoration: none; display: inline-block; margin-bottom: 20px; }
        .content { background: #16213e; padding: 30px; border-radius: 15px; }
        .tool { background: #0f3460; padding: 15px; border-radius: 10px; margin: 10px 0; }
    </style>
</head>
<body>
    <a href="/" class="back">← Back to Launcher</a>
    <h1>🔧 Tools & Actions</h1>
    <div class="content">
        <p>Tools will be available soon. For now, use the CLI commands:</p>
        <code>unifiedjarvis tools</code>
    </div>
</body>
</html>"""
            
            def _create_settings_page(self):
                """Create settings page"""
                return """<!DOCTYPE html>
<html>
<head>
    <title>Settings</title>
    <style>
        body { font-family: Arial, sans-serif; background: #1a1a2e; color: white; padding: 20px }
        h1 { color: #4ecca3; }
        .back { color: #888; text-decoration: none; display: inline-block; margin-bottom: 20px }
        .content { background: #16213e; padding: 30px; border-radius: 15px; }
    </style>
</head>
<body>
    <a href="/" class="back">← Back to Launcher</a>
    <h1>⚙️ Settings</h1>
                <div class="content">
        <p>Configuration can be edited in: <code>config/unified_config.json</code></p>
                <p>For now, use the CLI command: <code>unifiedjarvis config-info</code></p>
            </div>
</body>
</html>"""
        
        self.server = HTTPServer(('localhost', self.port), Handler)
        print(f"🌐 Launcher started at http://localhost:{self.port}")
        print(f"📁 Serving from: {self.base_dir}")
        print("Press Ctrl+C to stop")
        
        self.server.serve_forever()
    
    def start(self):
        """Start the launcher"""
        print("🚀 Starting Modern Web Launcher...")
        print("Opening browser...")
        
        # Start server in background thread
        server_thread = threading.Thread(target=self._start_server, daemon=True)
        server_thread.start()
        
        # Wait a moment for server to start
        time.sleep(1)
        
        # Open browser
        webbrowser.open(f"http://localhost:{self.port}")
        
        # Keep main thread alive
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Launcher stopped")
            if self.server:
                self.server.shutdown()


def main():
    """Main entry point"""
    launcher = ModernLauncher()
    launcher.start()


if __name__ == "__main__":
    main()
