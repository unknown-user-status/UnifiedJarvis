"""
UnifiedJarvis Web Server

Provides a comprehensive web interface for all UnifiedJarvis functionality.
Includes voice mode, text mode, memory management, engine status, and real-time updates.
"""

import asyncio
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

try:
    from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.staticfiles import StaticFiles
    import uvicorn
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

from ..config import get_config
from ..engine import get_engine_manager
from ..memory import load_memory, remember, forget, get_conversation_history, save_conversation
from ..tools import get_tool_registry, register_basic_tools


@dataclass
class WebServerConfig:
    """Configuration for web server"""
    host: str = "127.0.0.1"
    port: int = 8000
    debug: bool = False


class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass


class WebServer:
    """
    Comprehensive web server for UnifiedJarvis.
    
    Provides:
    - Voice mode with WebRTC/audio streaming
    - Text mode with real-time chat
    - Memory management interface
    - Engine status and selection
    - Tool management
    - Real-time updates via WebSocket
    """
    
    def __init__(self, config: Optional[WebServerConfig] = None):
        if not FASTAPI_AVAILABLE:
            raise ImportError(
                "FastAPI is required for web server. "
                "Install with: pip install fastapi uvicorn"
            )
        
        self.config = config or WebServerConfig()
        self.app = FastAPI(title="UnifiedJarvis", version="0.4.0")
        self.manager = ConnectionManager()
        
        # Setup CORS
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Setup routes
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup all API routes"""
        
        @self.app.get("/", response_class=HTMLResponse)
        async def root():
            """Serve the main web UI"""
            return self._get_comprehensive_html_ui()
        
        @self.app.get("/api/health")
        async def health():
            """Health check endpoint"""
            return {"status": "ok", "version": "0.4.0"}
        
        @self.app.get("/api/config")
        async def get_config_api():
            """Get current configuration"""
            config = get_config()
            return {
                "engine": config.engine.primary_engine,
                "voice_enabled": config.voice.enabled,
                "memory_enabled": config.memory.enabled,
                "ui_primary": config.ui.primary_interface,
            }
        
        @self.app.get("/api/engines")
        async def get_engines():
            """Get engine status"""
            try:
                manager = get_engine_manager()
                available = manager.list_available_engines()
                all_engines = manager.list_all_engines()
                
                engines_info = {}
                for engine_name in all_engines:
                    status = manager.get_engine_info(engine_name)
                    engines_info[engine_name] = status
                
                return {
                    "available": available,
                    "primary": manager._primary_engine,
                    "engines": engines_info
                }
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/api/engines/select")
        async def select_engine(data: Dict[str, Any]):
            """Select primary engine"""
            try:
                engine_name = data.get("engine")
                if not engine_name:
                    raise HTTPException(status_code=400, detail="Engine name required")
                
                manager = get_engine_manager()
                # This would need to be implemented in the manager
                return {"status": "ok", "selected_engine": engine_name}
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/api/memory")
        async def get_memory_api(category: Optional[str] = None):
            """Get memory contents"""
            memory = load_memory()
            
            if category:
                if category in memory:
                    return {category: memory[category]}
                else:
                    raise HTTPException(status_code=404, detail=f"Category {category} not found")
            
            return memory
        
        @self.app.post("/api/memory/remember")
        async def remember_api(data: Dict[str, Any]):
            """Store information in memory"""
            key = data.get("key")
            value = data.get("value")
            category = data.get("category", "notes")
            
            if not key or not value:
                raise HTTPException(status_code=400, detail="key and value are required")
            
            result = remember(key, value, category)
            
            # Broadcast update
            await self.manager.broadcast({
                "type": "memory_update",
                "action": "remember",
                "key": key,
                "value": value,
                "category": category
            })
            
            return {"status": "ok", "message": result}
        
        @self.app.delete("/api/memory/forget")
        async def forget_api(data: Dict[str, Any]):
            """Remove information from memory"""
            key = data.get("key")
            category = data.get("category", "notes")
            
            if not key:
                raise HTTPException(status_code=400, detail="key is required")
            
            result = forget(key, category)
            
            # Broadcast update
            await self.manager.broadcast({
                "type": "memory_update",
                "action": "forget",
                "key": key,
                "category": category
            })
            
            return {"status": "ok", "message": result}
        
        @self.app.get("/api/history")
        async def get_history_api(count: int = 10):
            """Get conversation history"""
            history = get_conversation_history()
            recent = list(history.messages)[-count:]
            
            return {
                "session_id": history.session_id,
                "total_messages": len(history.messages),
                "recent": [
                    {
                        "role": msg.role,
                        "content": msg.content,
                        "timestamp": msg.timestamp,
                        "tool_calls": msg.tool_calls
                    }
                    for msg in recent
                ]
            }
        
        @self.app.post("/api/history/clear")
        async def clear_history_api():
            """Clear conversation history"""
            from ..memory import clear_history
            clear_history()
            
            await self.manager.broadcast({
                "type": "history_update",
                "action": "clear"
            })
            
            return {"status": "ok", "message": "History cleared"}
        
        @self.app.get("/api/tools")
        async def get_tools_api():
            """Get available tools"""
            registry = get_tool_registry()
            register_basic_tools(registry)
            
            tools = []
            for tool_name in registry.list_tools():
                tool = registry.get_tool(tool_name)
                tools.append({
                    "name": tool.metadata.name,
                    "description": tool.metadata.description,
                    "category": tool.metadata.category
                })
            
            return {"tools": tools}
        
        @self.app.post("/api/ask")
        async def ask_api(data: Dict[str, Any]):
            """Ask a question in text mode"""
            question = data.get("question")
            engine = data.get("engine")
            
            if not question:
                raise HTTPException(status_code=400, detail="question is required")
            
            try:
                # Add to conversation history
                from ..memory import add_message
                add_message("user", question)
                
                # Get engine and generate response
                manager = get_engine_manager()
                
                # For text mode, prefer text-capable engines
                # Try gemini_live_text first, then fallback to other engines
                text_engine = None
                if engine:
                    # User specified an engine
                    try:
                        text_engine = manager.get_engine(engine)
                        if not hasattr(text_engine, 'generate'):
                            # Specified engine doesn't support text, try to find one that does
                            text_engine = None
                    except:
                        text_engine = None
                
                # If no suitable engine, try to find one that supports text generation
                if not text_engine:
                    for engine_name in ['gemini_live_text', 'ollama', 'openai', 'anthropic']:
                        try:
                            test_engine = manager.get_engine(engine_name)
                            if hasattr(test_engine, 'generate'):
                                text_engine = test_engine
                                break
                        except:
                            continue
                
                # If still no engine, use the primary engine
                if not text_engine:
                    text_engine = manager.get_engine(manager._primary_engine)
                
                # Build system prompt with memory
                from ..memory import load_memory, format_memory_for_prompt
                memory = load_memory()
                system_prompt = format_memory_for_prompt(memory)
                
                # Generate response
                if hasattr(text_engine, 'generate'):
                    response = await text_engine.generate(question, system_prompt=system_prompt)
                else:
                    response = "No text-capable engine available. Please configure an engine that supports text generation (Ollama, OpenAI, or Anthropic)."
                
                # Add assistant response to history
                add_message("assistant", response)
                
                # Broadcast update
                await self.manager.broadcast({
                    "type": "chat_update",
                    "role": "assistant",
                    "content": response
                })
                
                return {
                    "question": question,
                    "answer": response,
                    "engine": engine or manager._primary_engine
                }
                
            except Exception as e:
                error_msg = f"Error: {str(e)}"
                await self.manager.broadcast({
                    "type": "chat_update",
                    "role": "system",
                    "content": error_msg
                })
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            """WebSocket endpoint for real-time updates"""
            await self.manager.connect(websocket)
            try:
                while True:
                    data = await websocket.receive_json()
                    
                    # Handle different message types
                    if data.get("type") == "ping":
                        await websocket.send_json({"type": "pong"})
                    
            except WebSocketDisconnect:
                self.manager.disconnect(websocket)
    
    def _get_comprehensive_html_ui(self) -> str:
        """Generate comprehensive HTML UI with all features"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UnifiedJarvis - Complete AI Assistant</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
            background: #0f0f23; 
            color: #e0e0e0;
            line-height: 1.6;
        }
        
        /* Layout */
        .container { 
            max-width: 1400px; 
            margin: 0 auto; 
            padding: 20px;
            display: grid;
            grid-template-columns: 350px 1fr;
            gap: 20px;
            min-height: 100vh;
        }
        
        /* Sidebar */
        .sidebar {
            background: #1a1a2e;
            border-radius: 12px;
            padding: 20px;
            height: fit-content;
        }
        
        /* Main Content */
        .main-content {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }
        
        /* Cards */
        .card { 
            background: #16213e; 
            border-radius: 12px; 
            padding: 20px; 
            border: 1px solid #2a2a4a;
        }
        
        h1 { 
            font-size: 2em; 
            margin-bottom: 10px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        h2 { 
            margin-bottom: 15px; 
            color: #4ecca3;
            font-size: 1.3em;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .subtitle { 
            color: #888; 
            font-size: 0.9em; 
            margin-bottom: 20px;
        }
        
        /* Status indicators */
        .status { 
            display: inline-block; 
            padding: 4px 12px; 
            border-radius: 20px; 
            font-size: 0.8em; 
            font-weight: 600;
        }
        .status.ok { background: #4ecca3; color: #1a1a2e; }
        .status.error { background: #e94560; color: #fff; }
        .status.warning { background: #f9ca24; color: #1a1a2e; }
        
        /* Buttons */
        button { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #fff; 
            border: none; 
            padding: 10px 20px; 
            border-radius: 8px; 
            cursor: pointer; 
            font-size: 0.95em;
            font-weight: 500;
            margin: 5px;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        button:hover { 
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        button:active {
            transform: translateY(0);
        }
        button.secondary {
            background: #2a2a4a;
        }
        
        /* Forms */
        input, textarea, select { 
            width: 100%; 
            padding: 12px; 
            margin: 8px 0; 
            background: #0f3460; 
            border: 1px solid #2a2a4a;
            color: #e0e0e0; 
            border-radius: 8px;
            font-size: 0.95em;
            transition: border-color 0.2s;
        }
        input:focus, textarea:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        textarea { 
            min-height: 100px; 
            resize: vertical;
        }
        
        /* Response areas */
        .response { 
            background: #0f3460; 
            padding: 15px; 
            border-radius: 8px; 
            margin-top: 10px; 
            min-height: 50px;
            border-left: 3px solid #4ecca3;
        }
        
        /* Lists */
        .engine-list, .tool-list, .memory-list { 
            list-style: none; 
            padding: 0;
        }
        .engine-list li, .tool-list li, .memory-list li { 
            padding: 12px; 
            margin: 8px 0; 
            background: #0f3460; 
            border-radius: 8px;
            border-left: 3px solid #667eea;
        }
        
        /* Chat interface */
        .chat-container {
            display: flex;
            flex-direction: column;
            gap: 15px;
        }
        .chat-messages {
            flex: 1;
            min-height: 400px;
            max-height: 600px;
            overflow-y: auto;
            padding: 15px;
            background: #0f3460;
            border-radius: 8px;
        }
        .message {
            padding: 12px 16px;
            margin: 8px 0;
            border-radius: 12px;
            max-width: 80%;
        }
        .message.user {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin-left: auto;
        }
        .message.assistant {
            background: #2a2a4a;
            border: 1px solid #4ecca3;
        }
        .message.system {
            background: #f9ca24;
            color: #1a1a2e;
            text-align: center;
            max-width: 100%;
        }
        
        /* Tabs */
        .tabs {
            display: flex;
            gap: 5px;
            margin-bottom: 15px;
            border-bottom: 2px solid #2a2a4a;
        }
        .tab {
            padding: 10px 20px;
            cursor: pointer;
            border-bottom: 2px solid transparent;
            margin-bottom: -2px;
            transition: all 0.2s;
        }
        .tab.active {
            border-bottom-color: #4ecca3;
            color: #4ecca3;
        }
        .tab:hover {
            color: #4ecca3;
        }
        
        /* Tab content */
        .tab-content {
            display: none;
        }
        .tab-content.active {
            display: block;
        }
        
        /* Memory items */
        .memory-item { 
            padding: 10px; 
            margin: 5px 0; 
            background: #0f3460; 
            border-radius: 6px; 
            font-size: 0.9em;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .memory-item button {
            margin: 0;
            padding: 5px 10px;
            font-size: 0.8em;
            background: #e94560;
        }
        
        /* Voice section */
        .voice-section {
            text-align: center;
            padding: 20px;
        }
        .voice-button {
            width: 100px;
            height: 100px;
            border-radius: 50%;
            font-size: 2em;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 20px auto;
        }
        .voice-button.recording {
            animation: pulse 1.5s infinite;
            background: #e94560 !important;
        }
        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.1); }
        }
        
        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #1a1a2e;
        }
        ::-webkit-scrollbar-thumb {
            background: #2a2a4a;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #4ecca3;
        }
        
        /* Responsive */
        @media (max-width: 1024px) {
            .container {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Sidebar -->
        <div class="sidebar">
            <h1>🤖 UnifiedJarvis</h1>
            <p class="subtitle">Complete AI Assistant</p>
            
            <div class="card" style="margin-bottom: 20px;">
                <h2>⚙️ Quick Actions</h2>
                <button onclick="switchTab('chat')" style="width: 100%; margin: 5px 0;">💬 Chat Mode</button>
                <button onclick="switchTab('voice')" style="width: 100%; margin: 5px 0;" class="secondary">🎙️ Voice Mode</button>
                <button onclick="switchTab('memory')" style="width: 100%; margin: 5px 0;" class="secondary">🧠 Memory</button>
                <button onclick="switchTab('engines')" style="width: 100%; margin: 5px 0;" class="secondary">⚙️ Engines</button>
                <button onclick="switchTab('tools')" style="width: 100%; margin: 5px 0;" class="secondary">🔧 Tools</button>
            </div>
            
            <div class="card">
                <h2>📊 System Status</h2>
                <div id="systemStatus">Loading...</div>
            </div>
        </div>
        
        <!-- Main Content -->
        <div class="main-content">
            <!-- Chat Mode -->
            <div class="card tab-content active" id="chat-tab">
                <h2>💬 Chat Mode</h2>
                <div class="chat-container">
                    <div class="chat-messages" id="chatMessages">
                        <div class="message system">Welcome to UnifiedJarvis! Ask me anything.</div>
                    </div>
                    <div style="display: flex; gap: 10px;">
                        <input type="text" id="chatInput" placeholder="Type your message..." onkeypress="if(event.key==='Enter')sendMessage()">
                        <button onclick="sendMessage()">Send</button>
                        <select id="engineSelect" style="width: 150px;">
                            <option value="">Default Engine</option>
                        </select>
                    </div>
                </div>
            </div>
            
            <!-- Voice Mode -->
            <div class="card tab-content" id="voice-tab">
                <h2>🎙️ Voice Mode</h2>
                <div class="voice-section">
                    <button class="voice-button" id="voiceButton" onclick="toggleVoice()">
                        🎤
                    </button>
                    <p id="voiceStatus">Click to start recording</p>
                    <div class="response" id="voiceResponse" style="margin-top: 20px;">
                        Voice response will appear here...
                    </div>
                </div>
            </div>
            
            <!-- Memory Management -->
            <div class="card tab-content" id="memory-tab">
                <h2>🧠 Memory Management</h2>
                <div class="tabs">
                    <div class="tab active" onclick="showMemoryCategory('')">All</div>
                    <div class="tab" onclick="showMemoryCategory('identity')">Identity</div>
                    <div class="tab" onclick="showMemoryCategory('preferences')">Preferences</div>
                    <div class="tab" onclick="showMemoryCategory('projects')">Projects</div>
                    <div class="tab" onclick="showMemoryCategory('notes')">Notes</div>
                </div>
                <div id="memoryContent"></div>
                <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid #2a2a4a;">
                    <h3>Add New Memory</h3>
                    <input type="text" id="memKey" placeholder="Key">
                    <input type="text" id="memValue" placeholder="Value">
                    <select id="memCategory">
                        <option value="notes">Notes</option>
                        <option value="identity">Identity</option>
                        <option value="preferences">Preferences</option>
                        <option value="projects">Projects</option>
                        <option value="relationships">Relationships</option>
                        <option value="wishes">Wishes</option>
                    </select>
                    <button onclick="rememberItem()">Remember</button>
                </div>
            </div>
            
            <!-- Engine Status -->
            <div class="card tab-content" id="engines-tab">
                <h2>⚙️ Engine Status</h2>
                <button onclick="loadEngines()">Refresh</button>
                <div id="engineContent" style="margin-top: 15px;"></div>
            </div>
            
            <!-- Tools -->
            <div class="card tab-content" id="tools-tab">
                <h2>🔧 Available Tools</h2>
                <button onclick="loadTools()">Refresh</button>
                <div id="toolsContent" style="margin-top: 15px;"></div>
            </div>
        </div>
    </div>
    
    <script>
        // WebSocket connection for real-time updates
        let ws;
        
        function connectWebSocket() {
            ws = new WebSocket(`ws://${window.location.host}/ws`);
            
            ws.onopen = () => {
                console.log('WebSocket connected');
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                handleWebSocketMessage(data);
            };
            
            ws.onclose = () => {
                console.log('WebSocket disconnected, reconnecting...');
                setTimeout(connectWebSocket, 3000);
            };
            
            ws.onerror = (error) => {
                console.error('WebSocket error:', error);
            };
        }
        
        function handleWebSocketMessage(data) {
            switch(data.type) {
                case 'chat_update':
                    addChatMessage(data.role, data.content);
                    break;
                case 'memory_update':
                    loadMemory();
                    break;
                case 'history_update':
                    loadHistory();
                    break;
                case 'pong':
                    // Keep alive
                    break;
            }
        }
        
        // Tab switching
        function switchTab(tabName) {
            document.querySelectorAll('.tab-content').forEach(tab => {
                tab.classList.remove('active');
            });
            document.getElementById(tabName + '-tab').classList.add('active');
            
            // Load content for the tab
            if (tabName === 'memory') loadMemory();
            if (tabName === 'engines') loadEngines();
            if (tabName === 'tools') loadTools();
            if (tabName === 'chat') loadHistory();
        }
        
        // Chat functionality
        async function sendMessage() {
            const input = document.getElementById('chatInput');
            const engine = document.getElementById('engineSelect').value;
            const message = input.value.trim();
            
            if (!message) return;
            
            addChatMessage('user', message);
            input.value = '';
            
            try {
                const response = await fetch('/api/ask', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ question: message, engine: engine || null })
                });
                const data = await response.json();
                addChatMessage('assistant', data.answer);
            } catch (error) {
                addChatMessage('system', 'Error: ' + error.message);
            }
        }
        
        function addChatMessage(role, content) {
            const chatMessages = document.getElementById('chatMessages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${role}`;
            messageDiv.textContent = content;
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        // Voice mode (placeholder for now)
        let isRecording = false;
        function toggleVoice() {
            const button = document.getElementById('voiceButton');
            const status = document.getElementById('voiceStatus');
            
            if (!isRecording) {
                button.classList.add('recording');
                status.textContent = 'Recording... Click to stop';
                isRecording = true;
                // TODO: Implement actual voice recording
            } else {
                button.classList.remove('recording');
                status.textContent = 'Click to start recording';
                isRecording = false;
                // TODO: Process audio and get response
            }
        }
        
        // Memory management
        let currentMemoryCategory = '';
        
        async function loadMemory() {
            const content = document.getElementById('memoryContent');
            content.innerHTML = 'Loading...';
            
            try {
                const url = currentMemoryCategory 
                    ? `/api/memory?category=${currentMemoryCategory}`
                    : '/api/memory';
                const response = await fetch(url);
                const data = await response.json();
                
                content.innerHTML = '';
                
                if (currentMemoryCategory) {
                    for (const [key, entry] of Object.entries(data)) {
                        const value = entry.value || entry;
                        content.innerHTML += `
                            <div class="memory-item">
                                <span><strong>${key}:</strong> ${value}</span>
                                <button onclick="forgetItem('${key}')">Forget</button>
                            </div>
                        `;
                    }
                } else {
                    for (const [category, items] of Object.entries(data)) {
                        if (Object.keys(items).length > 0) {
                            content.innerHTML += `<h3 style="color: #4ecca3; margin: 15px 0 10px;">${category.toUpperCase()}</h3>`;
                            for (const [key, entry] of Object.entries(items)) {
                                const value = entry.value || entry;
                                content.innerHTML += `
                                    <div class="memory-item">
                                        <span><strong>${key}:</strong> ${value}</span>
                                        <button onclick="forgetItem('${key}', '${category}')">Forget</button>
                                    </div>
                                `;
                            }
                        }
                    }
                }
            } catch (error) {
                content.innerHTML = 'Error: ' + error.message;
            }
        }
        
        function showMemoryCategory(category) {
            currentMemoryCategory = category;
            document.querySelectorAll('#memory-tab .tab').forEach(tab => {
                tab.classList.remove('active');
            });
            event.target.classList.add('active');
            loadMemory();
        }
        
        async function rememberItem() {
            const key = document.getElementById('memKey').value;
            const value = document.getElementById('memValue').value;
            const category = document.getElementById('memCategory').value;
            
            if (!key || !value) {
                alert('Please enter both key and value');
                return;
            }
            
            try {
                const response = await fetch('/api/memory/remember', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ key, value, category })
                });
                const data = await response.json();
                alert(data.message);
                document.getElementById('memKey').value = '';
                document.getElementById('memValue').value = '';
                loadMemory();
            } catch (error) {
                alert('Error: ' + error.message);
            }
        }
        
        async function forgetItem(key, category = 'notes') {
            if (!confirm(`Forget "${key}"?`)) return;
            
            try {
                const response = await fetch('/api/memory/forget', {
                    method: 'DELETE',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ key, category })
                });
                const data = await response.json();
                alert(data.message);
                loadMemory();
            } catch (error) {
                alert('Error: ' + error.message);
            }
        }
        
        // Engine management
        async function loadEngines() {
            const content = document.getElementById('engineContent');
            content.innerHTML = 'Loading...';
            
            try {
                const response = await fetch('/api/engines');
                const data = await response.json();
                
                content.innerHTML = '';
                const engineSelect = document.getElementById('engineSelect');
                engineSelect.innerHTML = '<option value="">Default Engine</option>';
                
                for (const [name, info] of Object.entries(data.engines)) {
                    const status = info.available ? 'ok' : 'error';
                    const statusText = info.available ? '✓' : '✗';
                    
                    content.innerHTML += `
                        <li class="engine-list">
                            <span class="status ${status}">${statusText}</span>
                            <strong>${name}</strong> (${info.type})
                            <br><small style="color: #888;">${info.description}</small>
                            ${info.model ? `<br><small style="color: #888;">Model: ${info.model}</small>` : ''}
                            ${info.available ? `<button onclick="selectEngine('${name}')" style="margin-left: 10px; font-size: 0.8em;">Select</button>` : ''}
                        </li>
                    `;
                    
                    if (info.available) {
                        engineSelect.innerHTML += `<option value="${name}">${name}</option>`;
                    }
                }
                
                content.innerHTML += `<p style="margin-top: 15px;"><strong>Primary:</strong> ${data.primary}</p>`;
                content.innerHTML += `<p><strong>Available:</strong> ${data.available.join(', ')}</p>`;
            } catch (error) {
                content.innerHTML = 'Error: ' + error.message;
            }
        }
        
        async function selectEngine(engineName) {
            try {
                const response = await fetch('/api/engines/select', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ engine: engineName })
                });
                const data = await response.json();
                alert(`Selected ${engineName} as primary engine`);
                loadEngines();
            } catch (error) {
                alert('Error: ' + error.message);
            }
        }
        
        // Tools management
        async function loadTools() {
            const content = document.getElementById('toolsContent');
            content.innerHTML = 'Loading...';
            
            try {
                const response = await fetch('/api/tools');
                const data = await response.json();
                
                content.innerHTML = '<ul class="tool-list">';
                data.tools.forEach(tool => {
                    content.innerHTML += `
                        <li>
                            <strong>${tool.name}</strong>
                            <br><small style="color: #888;">${tool.description}</small>
                            <br><small style="color: #667eea;">Category: ${tool.category}</small>
                        </li>
                    `;
                });
                content.innerHTML += '</ul>';
            } catch (error) {
                content.innerHTML = 'Error: ' + error.message;
            }
        }
        
        // History
        async function loadHistory() {
            try {
                const response = await fetch('/api/history?count=20');
                const data = await response.json();
                
                const chatMessages = document.getElementById('chatMessages');
                chatMessages.innerHTML = '';
                
                data.recent.forEach(msg => {
                    addChatMessage(msg.role, msg.content);
                });
            } catch (error) {
                console.error('Error loading history:', error);
            }
        }
        
        // System status
        async function loadSystemStatus() {
            const statusDiv = document.getElementById('systemStatus');
            
            try {
                const healthResponse = await fetch('/api/health');
                const healthData = await healthResponse.json();
                
                const engineResponse = await fetch('/api/engines');
                const engineData = await engineResponse.json();
                
                statusDiv.innerHTML = `
                    <p><span class="status ok">✓</span> System: ${healthData.status}</p>
                    <p><span class="status ok">✓</span> Version: ${healthData.version}</p>
                    <p><span class="status ${engineData.available.length > 0 ? 'ok' : 'error'}">
                        ${engineData.available.length > 0 ? '✓' : '✗'}
                    </span> Engines: ${engineData.available.length} available</p>
                    <p><strong>Primary:</strong> ${engineData.primary}</p>
                `;
            } catch (error) {
                statusDiv.innerHTML = `<p class="status error">Error loading status</p>`;
            }
        }
        
        // Initialize
        document.addEventListener('DOMContentLoaded', () => {
            connectWebSocket();
            loadSystemStatus();
            loadEngines();
            loadTools();
            loadMemory();
            
            // Keep alive ping
            setInterval(() => {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({ type: 'ping' }));
                }
            }, 30000);
        });
    </script>
</body>
</html>
        """
    
    async def start(self):
        """Start the web server"""
        import uvicorn
        config = uvicorn.Config(
            self.app,
            host=self.config.host,
            port=self.config.port,
            log_level="info" if self.config.debug else "warning"
        )
        server = uvicorn.Server(config)
        await server.serve()
    
    def run(self):
        """Run the web server (blocking)"""
        import uvicorn
        uvicorn.run(
            self.app,
            host=self.config.host,
            port=self.config.port,
            log_level="info" if self.config.debug else "warning"
        )


def create_web_server(config: Optional[WebServerConfig] = None) -> WebServer:
    """Factory function to create web server"""
    return WebServer(config)


if __name__ == "__main__":
    server = create_web_server()
    print(f"🌐 Starting UnifiedJarvis Web Server on http://{server.config.host}:{server.config.port}")
    server.run()
