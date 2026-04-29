"""
UnifiedJarvis GUI Launcher

A proper desktop application launcher with visual interface
for all UnifiedJarvis functionality.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import subprocess
import sys
import os
from pathlib import Path
import json
from typing import Optional


class UnifiedJarvisLauncher:
    """GUI Launcher for UnifiedJarvis"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("UnifiedJarvis Launcher")
        self.root.geometry("800x600")
        self.root.configure(bg="#1a1a2e")
        
        # Set window icon if available
        try:
            self.root.iconbitmap("icon.ico")
        except:
            pass
        
        self.process: Optional[subprocess.Popen] = None
        self.venv_path = self._find_venv()
        
        self._setup_ui()
        self._load_config()
    
    def _find_venv(self) -> Optional[Path]:
        """Find virtual environment"""
        base_dir = Path(__file__).parent
        
        for venv_name in ["venv", ".venv"]:
            venv_path = base_dir / venv_name
            if venv_path.exists():
                return venv_path
        
        return None
    
    def _get_python_exe(self) -> str:
        """Get Python executable path"""
        if self.venv_path:
            if os.name == "nt":  # Windows
                return str(self.venv_path / "Scripts" / "python.exe")
            else:
                return str(self.venv_path / "bin" / "python")
        else:
            return sys.executable
    
    def _setup_ui(self):
        """Setup the GUI interface"""
        # Header
        self._create_header()
        
        # Main content area with tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Voice Mode Tab
        self._create_voice_tab()
        
        # Text Mode Tab
        self._create_text_tab()
        
        # Memory Tab
        self._create_memory_tab()
        
        # Engines Tab
        self._create_engines_tab()
        
        # Tools Tab
        self._create_tools_tab()
        
        # Settings Tab
        self._create_settings_tab()
        
        # Diagnostics Tab
        self._create_diagnostics_tab()
        
        # Status bar
        self._create_status_bar()
    
    def _create_header(self):
        """Create header section"""
        header_frame = tk.Frame(self.root, bg="#16213e", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="🤖 UnifiedJarvis",
            font=("Arial", 24, "bold"),
            bg="#16213e",
            fg="#4ecca3"
        )
        title_label.pack(pady=10)
        
        # Subtitle
        subtitle_label = tk.Label(
            header_frame,
            text="OpenJarvis Framework + Jarvis-MK37 Voice Capabilities",
            font=("Arial", 10),
            bg="#16213e",
            fg="#888888"
        )
        subtitle_label.pack()
    
    def _create_voice_tab(self):
        """Create voice mode tab"""
        voice_frame = tk.Frame(self.notebook, bg="#1a1a2e")
        
        # Voice Mode Section
        voice_section = tk.LabelFrame(
            voice_frame,
            text="🎙️ Voice Mode",
            font=("Arial", 12, "bold"),
            bg="#1a1a2e",
            fg="#4ecca3",
            bd=2,
            relief=tk.GROOVE
        )
        voice_section.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Engine Selection
        engine_frame = tk.Frame(voice_section, bg="#1a1a2e")
        engine_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(engine_frame, text="Select Engine:", bg="#1a1a2e", fg="#e0e0e0").pack(side=tk.LEFT)
        
        self.voice_engine_var = tk.StringVar(value="gemini_live")
        engine_combo = ttk.Combobox(
            engine_frame,
            textvariable=self.voice_engine_var,
            values=["gemini_live", "ollama", "openai", "anthropic"],
            state="readonly",
            width=20
        )
        engine_combo.pack(side=tk.LEFT, padx=10)
        
        # Start Button
        start_voice_btn = tk.Button(
            voice_section,
            text="🎙️ Start Voice Mode",
            font=("Arial", 12, "bold"),
            bg="#4ecca3",
            fg="#1a1a2e",
            command=self._start_voice_mode,
            height=2,
            width=20
        )
        start_voice_btn.pack(pady=20)
        
        # Voice Settings
        settings_frame = tk.LabelFrame(
            voice_section,
            text="Voice Settings",
            bg="#1a1a2e",
            fg="#888888",
            bd=1,
            relief=tk.GROOVE
        )
        settings_frame.pack(fill=tk.X, pady=10)
        
        # Sensitivity Slider
        tk.Label(settings_frame, text="Microphone Sensitivity:", bg="#1a1a2e", fg="#e0e0e0").pack(anchor=tk.W, padx=10)
        
        self.sensitivity_var = tk.DoubleVar(value=0.018)
        sensitivity_slider = tk.Scale(
            settings_frame,
            from_=0.001,
            to=0.1,
            orient=tk.HORIZONTAL,
            variable=self.sensitivity_var,
            bg="#1a1a2e",
            fg="#e0e0e0",
            highlightthickness=0
        )
        sensitivity_slider.pack(fill=tk.X, padx=10, pady=5)
        
        # Silence Duration
        tk.Label(settings_frame, text="Silence Duration (seconds):", bg="#1a1a2e", fg="#e0e0e0").pack(anchor=tk.W, padx=10)
        
        self.silence_var = tk.DoubleVar(value=1.2)
        silence_slider = tk.Scale(
            settings_frame,
            from_=0.5,
            to=3.0,
            orient=tk.HORIZONTAL,
            variable=self.silence_var,
            bg="#1a1a2e",
            fg="#e0e0e0",
            highlightthickness=0
        )
        silence_slider.pack(fill=tk.X, padx=10, pady=5)
        
        # Auto-Calibration Checkbox
        self.autocalibrate_var = tk.BooleanVar(value=True)
        autocalibrate_check = tk.Checkbutton(
            settings_frame,
            text="Auto-calibrate microphone",
            variable=self.autocalibrate_var,
            bg="#1a1a2e",
            fg="#e0e0e0",
            selectcolor="#4ecca3"
        )
        autocalibrate_check.pack(anchor=tk.W, padx=10, pady=5)
        
        self.notebook.add(voice_frame, text="🎙️ Voice Mode")
    
    def _create_text_tab(self):
        """Create text mode tab"""
        text_frame = tk.Frame(self.notebook, bg="#1a1a2e")
        
        # Text Mode Section
        text_section = tk.LabelFrame(
            text_frame,
            text="💬 Text Mode",
            font=("Arial", 12, "bold"),
            bg="#1a1a2e",
            fg="#4ecca3",
            bd=2,
            relief=tk.GROOVE
        )
        text_section.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Engine Selection
        engine_frame = tk.Frame(text_section, bg="#1a1a2e")
        engine_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(engine_frame, text="Select Engine:", bg="#1a1a2e", fg="#e0e0e0").pack(side=tk.LEFT)
        
        self.text_engine_var = tk.StringVar(value="gemini_live")
        engine_combo = ttk.Combobox(
            engine_frame,
            textvariable=self.text_engine_var,
            values=["gemini_live", "ollama", "openai", "anthropic"],
            state="readonly",
            width=20
        )
        engine_combo.pack(side=tk.LEFT, padx=10)
        
        # Chat Area
        chat_frame = tk.LabelFrame(
            text_section,
            text="Conversation",
            bg="#1a1a2e",
            fg="#888888",
            bd=1,
            relief=tk.GROOVE
        )
        chat_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            bg="#0f3460",
            fg="#e0e0e0",
            font=("Arial", 10),
            height=15,
            wrap=tk.WORD
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Input Area
        input_frame = tk.Frame(text_section, bg="#1a1a2e")
        input_frame.pack(fill=tk.X, pady=10)
        
        self.text_input = tk.Entry(
            input_frame,
            font=("Arial", 11),
            bg="#0f3460",
            fg="#e0e0e0",
            insertbackground="#0f3460"
        )
        self.text_input.pack(fill=tk.X, padx=10, pady=5)
        self.text_input.bind("<Return>", self._send_text_message)
        
        # Send Button
        send_btn = tk.Button(
            input_frame,
            text="Send",
            bg="#4ecca3",
            fg="#1a1a2e",
            command=self._send_text_message,
            width=10
        )
        send_btn.pack(side=tk.RIGHT, padx=10)
        
        # Clear Button
        clear_btn = tk.Button(
            input_frame,
            text="Clear",
            bg="#2a2a4a",
            fg="#e0e0e0",
            command=self._clear_chat,
            width=10
        )
        clear_btn.pack(side=tk.RIGHT, padx=5)
        
        self.notebook.add(text_frame, text="💬 Text Mode")
    
    def _create_memory_tab(self):
        """Create memory tab"""
        memory_frame = tk.Frame(self.notebook, bg="#1a1a2e")
        
        # Memory Section
        memory_section = tk.LabelFrame(
            memory_frame,
            text="🧠 Memory Management",
            font=("Arial", 12, "bold"),
            bg="#1a1a2e",
            fg="#4ecca3",
            bd=2,
            relief=tk.GROOVE
        )
        memory_section.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Memory Display
        display_frame = tk.LabelFrame(
            memory_section,
            text="Memory Contents",
            bg="#1a1a2e",
            fg="#888888",
            bd=1,
            relief=tk.GROOVE
        )
        display_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.memory_display = scrolledtext.ScrolledText(
            display_frame,
            bg="#0f3460",
            fg="#e0e0e0",
            font=("Arial", 9),
            height=15,
            wrap=tk.WORD
        )
        self.memory_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Memory Controls
        control_frame = tk.Frame(memory_section, bg="#1a1a2e")
        control_frame.pack(fill=tk.X, pady=10)
        
        # Add Memory
        add_frame = tk.LabelFrame(
            control_frame,
            text="Add Memory",
            bg="#1a1a2e",
            fg="#4ecca3",
            bd=1,
            relief=tk.GROOVE
        )
        add_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(add_frame, text="Key:", bg="#1a1a2e", fg="#e0e0e0").grid(row=0, column=0, padx=5, pady=2, sticky=tk.W)
        self.memory_key = tk.Entry(add_frame, bg="#0f3460", fg="#e0e0e0")
        self.memory_key.grid(row=0, column=1, padx=5, pady=2, sticky=tk.EW)
        
        tk.Label(add_frame, text="Value:", bg="#1a1a2e", fg="#e0e0e0").grid(row=1, column=0, padx=5, pady=2, sticky=tk.W)
        self.memory_value = tk.Entry(add_frame, bg="#0f3460", fg="#e0e0e0")
        self.memory_value.grid(row=1, column=1, padx=5, pady=2, sticky=tk.EW)
        
        tk.Label(add_frame, text="Category:", bg="#1a1a2e", fg="#e0e0e0").grid(row=2, column=0, padx=5, pady=2, sticky=tk.W)
        self.memory_category = ttk.Combobox(
            add_frame,
            values=["notes", "identity", "preferences", "projects", "relationships", "wishes"],
            state="readonly"
        )
        self.memory_category.set("notes")
        self.memory_category.grid(row=2, column=1, padx=5, pady=2, sticky=tk.EW)
        
        add_frame.grid_columnconfigure(1, weight=1)
        
        button_frame = tk.Frame(control_frame, bg="#1a1a2e")
        button_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(button_frame, text="Add", bg="#4ecca3", fg="#1a1a2e", command=self._add_memory).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Refresh", bg="#2a2a4a", fg="#e0e0e0", command=self._refresh_memory).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Delete Selected", bg="#e94560", fg="#e0e0e0", command=self._delete_memory).pack(side=tk.LEFT, padx=5)
        
        self.notebook.add(memory_frame, text="🧠 Memory")
    
    def _create_engines_tab(self):
        """Create engines tab"""
        engines_frame = tk.Frame(self.notebook, bg="#1a1a2e")
        
        # Engines Section
        engines_section = tk.LabelFrame(
            engines_frame,
            text="⚙️ Engine Management",
            font=("Arial", 12, "bold"),
            bg="#1a1a2e",
            fg="#4ecca3",
            bd=2,
            relief=tk.GROOVE
        )
        engines_section.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Engine Status Display
        status_frame = tk.LabelFrame(
            engines_section,
            text="Engine Status",
            bg="#1a1a2e",
            fg="#888888",
            bd=1,
            relief=tk.GROOVE
        )
        status_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.engines_display = scrolledtext.ScrolledText(
            status_frame,
            bg="#0f3460",
            fg="#e0e0e0",
            font=("Arial", 9),
            height=20,
            wrap=tk.WORD
        )
        self.engines_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Engine Controls
        control_frame = tk.Frame(engines_section, bg="#1a1a2e")
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="🔄 Refresh Status", bg="#4ecca3", fg="#1a1a2e", command=self._refresh_engines).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="📊 Check All", bg="#2a2a4a", fg="#e0e0e0", command=self._check_all_engines).pack(side=tk.LEFT, padx=5)
        
        self.notebook.add(engines_frame, text="⚙️ Engines")
    
    def _create_tools_tab(self):
        """Create tools tab"""
        tools_frame = tk.Frame(self.notebook, bg="#1a1a2e")
        
        # Tools Section
        tools_section = tk.LabelFrame(
            tools_frame,
            text="🔧 Tools & Actions",
            font=("Arial", 12, "bold"),
            bg="#1a1a2e",
            fg="#4ecca3",
            bd=2,
            relief=tk.GROOVE
        )
        tools_section.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tools Display
        tools_display_frame = tk.LabelFrame(
            tools_section,
            text="Available Tools",
            bg="#1a1a2e",
            fg="#888888",
            bd=1,
            relief=tk.GROOVE
        )
        tools_display_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.tools_display = scrolledtext.ScrolledText(
            tools_display_frame,
            bg="#0f3460",
            fg="#e0e0e0",
            font=("Arial", 9),
            height=20,
            wrap=tk.WORD
        )
        self.tools_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tools Controls
        control_frame = tk.Frame(tools_section, bg="#1a1a2e")
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="🔄 Refresh Tools", bg="#4ecca3", fg="#1a1a2e", command=self._refresh_tools).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="📋 List Categories", bg="#2a2a4a", fg="#e0e0e0", command=self._list_tool_categories).pack(side=tk.LEFT, padx=5)
        
        self.notebook.add(tools_frame, text="🔧 Tools")
    
    def _create_settings_tab(self):
        """Create settings tab"""
        settings_frame = tk.Frame(self.notebook, bg="#1a1a2e")
        
        # Settings Section
        settings_section = tk.LabelFrame(
            settings_frame,
            text="⚙️ Settings",
            font=("Arial", 12, "bold"),
            bg="#1a1a2e",
            fg="#4ecca3",
            bd=2,
            relief=tk.GROOVE
        )
        settings_section.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configuration Display
        config_frame = tk.LabelFrame(
            settings_section,
            text="Current Configuration",
            bg="#1a1a2e",
            fg="#888888",
            bd=1,
            relief=tk.GROOVE
        )
        config_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.config_display = scrolledtext.ScrolledText(
            config_frame,
            bg="#0f3460",
            fg="#e0e0e0",
            font=("Arial", 9),
            height=15,
            wrap=tk.WORD
        )
        self.config_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Settings Controls
        control_frame = tk.Frame(settings_section, bg="#1a1a2e")
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="🔄 Refresh Config", bg="#4ecca3", fg="#1a1a2e", command=self._refresh_config).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="📝 Edit Config", bg="#2a2a4a", fg="#e0e0e0", command=self._edit_config).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="💾 Save Config", bg="#4ecca3", fg="#1a1a2e", command=self._save_config).pack(side=tk.LEFT, padx=5)
        
        self.notebook.add(settings_frame, text="⚙️ Settings")
    
    def _create_diagnostics_tab(self):
        """Create diagnostics tab"""
        diagnostics_frame = tk.Frame(self.notebook, bg="#1a1a2e")
        
        # Diagnostics Section
        diagnostics_section = tk.LabelFrame(
            diagnostics_frame,
            text="🔍 System Diagnostics",
            font=("Arial", 12, "bold"),
            bg="#1a1a2e",
            fg="#4ecca3",
            bd=2,
            relief=tk.GROOVE
        )
        diagnostics_section.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Diagnostics Display
        diag_display_frame = tk.LabelFrame(
            diagnostics_section,
            text="System Status",
            bg="#1a1a2e",
            fg="#888888",
            bd=1,
            relief=tk.GROOVE
        )
        diag_display_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.diagnostics_display = scrolledtext.ScrolledText(
            diag_display_frame,
            bg="#0f3460",
            fg="#e0e0e0",
            font=("Arial", 9),
            height=20,
            wrap=tk.WORD
        )
        self.diagnostics_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Diagnostics Controls
        control_frame = tk.Frame(diagnostics_section, bg="#1a1a2e")
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="🔍 Run Diagnostics", bg="#4ecca3", fg="#1a1a2e", command=self._run_diagnostics).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="🧹 Clear Output", bg="#2a2a4a", fg="#e0e0e0", command=self._clear_diagnostics).pack(side=tk.LEFT, padx=5)
        
        self.notebook.add(diagnostics_frame, text="🔍 Diagnostics")
    
    def _create_status_bar(self):
        """Create status bar"""
        status_bar = tk.Frame(self.root, bg="#0f0f23", height=30)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        status_bar.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_bar,
            text="Ready",
            bg="#0f0f23",
            fg="#4ecca3",
            font=("Arial", 9)
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Version info
        version_label = tk.Label(
            status_bar,
            text="v0.4.0",
            bg="#0f0f23",
            fg="#888888",
            font=("Arial", 8)
        )
        version_label.pack(side=tk.RIGHT, padx=10)
    
    def _load_config(self):
        """Load configuration"""
        config_path = Path(__file__).parent / "config" / "unified_config.json"
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    self.config_data = json.load(f)
            except:
                self.config_data = {}
        else:
            self.config_data = {}
    
    # Voice Mode Methods
    def _start_voice_mode(self):
        """Start voice mode in background"""
        if self.process and self.process.poll() is None:
            messagebox.showwarning("Already Running", "A process is already running. Stop it first.")
            return
        
        engine = self.voice_engine_var.get()
        self.status_label.config(text=f"Starting voice mode with {engine}...")
        
        try:
            python_exe = self._get_python_exe()
            self.process = subprocess.Popen(
                [python_exe, "main.py", "--mode", "voice"],
                cwd=Path(__file__).parent,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Monitor process in background
            threading.Thread(target=self._monitor_process, daemon=True).start()
            
            self.status_label.config(text=f"Voice mode running ({engine})")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start voice mode: {e}")
            self.status_label.config(text="Error starting voice mode")
    
    # Text Mode Methods
    def _send_text_message(self, event=None):
        """Send text message"""
        message = self.text_input.get().strip()
        if not message:
            return
        
        self.chat_display.insert(tk.END, f"You: {message}\n")
        self.text_input.delete(0, tk.END)
        
        # Add to conversation history
        try:
            python_exe = self._get_python_exe()
            result = subprocess.run(
                [python_exe, "-c", f"from unifiedjarvis.memory import add_message; add_message('user', '{message}')"],
                cwd=Path(__file__).parent,
                capture_output=True,
                text=True
            )
        except:
            pass
        
        self.chat_display.see(tk.END)
    
    def _clear_chat(self):
        """Clear chat display"""
        self.chat_display.delete(1.0, tk.END)
    
    # Memory Methods
    def _refresh_memory(self):
        """Refresh memory display"""
        self.status_label.config(text="Loading memory...")
        
        try:
            python_exe = self._get_python_exe()
            result = subprocess.run(
                [python_exe, "-c", "from unifiedjarvis.memory import load_memory; import json; print(json.dumps(load_memory(), indent=2))"],
                cwd=Path(__file__).parent,
                capture_output=True,
                text=True
            )
            
            self.memory_display.delete(1.0, tk.END)
            self.memory_display.insert(tk.END, result.stdout)
            self.status_label.config(text="Memory loaded")
            
        except Exception as e:
            self.memory_display.delete(1.0, tk.END)
            self.memory_display.insert(tk.END, f"Error loading memory: {e}")
            self.status_label.config(text="Error loading memory")
    
    def _add_memory(self):
        """Add memory item"""
        key = self.memory_key.get().strip()
        value = self.memory_value.get().strip()
        category = self.memory_category.get()
        
        if not key or not value:
            messagebox.showwarning("Input Error", "Please enter both key and value")
            return
        
        try:
            python_exe = self._get_python_exe()
            result = subprocess.run(
                [python_exe, "-c", f"from unifiedjarvis.memory import remember; print(remember('{key}', '{value}', '{category}'))"],
                cwd=Path(__file__).parent,
                capture_output=True,
                text=True
            )
            
            messagebox.showinfo("Memory Added", result.stdout.strip())
            
            # Clear inputs
            self.memory_key.delete(0, tk.END)
            self.memory_value.delete(0, tk.END)
            
            # Refresh display
            self._refresh_memory()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add memory: {e}")
    
    def _delete_memory(self):
        """Delete selected memory"""
        messagebox.showinfo("Info", "Select the key to delete in the memory display, then use the key as input")
        
        key = tk.simpledialog.askstring("Delete Memory", "Enter the key to delete:")
        if not key:
            return
        
        category = self.memory_category.get()
        
        try:
            python_exe = self._get_python_exe()
            result = subprocess.run(
                [python_exe, "-c", f"from unifiedjarvis.memory import forget; print(forget('{key}', '{category}'))"],
                cwd=Path(__file__).parent,
                capture_output=True,
                text=True
            )
            
            messagebox.showinfo("Memory Deleted", result.stdout.strip())
            self._refresh_memory()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete memory: {e}")
    
    # Engines Methods
    def _refresh_engines(self):
        """Refresh engine status"""
        self.status_label.config(text="Checking engines...")
        
        try:
            python_exe = self._get_python_exe()
            result = subprocess.run(
                [python_exe, "-m", "unifiedjarvis.cli", "engines"],
                cwd=Path(__file__).parent,
                capture_output=True,
                text=True
            )
            
            self.engines_display.delete(1.0, tk.END)
            self.engines_display.insert(tk.END, result.stdout)
            self.status_label.config(text="Engine status updated")
            
        except Exception as e:
            self.engines_display.delete(1.0, tk.END)
            self.engines_display.insert(tk.END, f"Error checking engines: {e}")
            self.status_label.config(text="Error checking engines")
    
    def _check_all_engines(self):
        """Check all engines"""
        self._refresh_engines()
    
    # Tools Methods
    def _refresh_tools(self):
        """Refresh tools list"""
        self.status_label.config(text="Loading tools...")
        
        try:
            python_exe = self._get_python_exe()
            result = subprocess.run(
                [python_exe, "-m", "unifiedjarvis.cli", "tools"],
                cwd=Path(__file__).parent,
                capture_output=True,
                text=True
            )
            
            self.tools_display.delete(1.0, tk.END)
            self.tools_display.insert(tk.END, result.stdout)
            self.status_label.config(text="Tools loaded")
            
        except Exception as e:
            self.tools_display.delete(1.0, tk.END)
            self.tools_display.insert(tk.END, f"Error loading tools: {e}")
            self.status_label.config(text="Error loading tools")
    
    def _list_tool_categories(self):
        """List tool categories"""
        messagebox.showinfo("Tool Categories", "Available categories:\n\n- JARVIS_ACTION\n- SYSTEM\n- INFORMATION")
    
    # Settings Methods
    def _refresh_config(self):
        """Refresh configuration display"""
        self.status_label.config(text="Loading configuration...")
        
        try:
            config_path = Path(__file__).parent / "config" / "unified_config.json"
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                self.config_display.delete(1.0, tk.END)
                self.config_display.insert(tk.END, json.dumps(config_data, indent=2))
                self.status_label.config(text="Configuration loaded")
            else:
                self.config_display.delete(1.0, tk.END)
                self.config_display.insert(tk.END, "Configuration file not found")
                self.status_label.config(text="Config file not found")
                
        except Exception as e:
            self.config_display.delete(1.0, tk.END)
            self.config_display.insert(tk.END, f"Error loading config: {e}")
            self.status_label.config(text="Error loading config")
    
    def _edit_config(self):
        """Edit configuration"""
        config_path = Path(__file__).parent / "config" / "unified_config.json"
        
        if config_path.exists():
            try:
                os.startfile(config_path)
                self.status_label.config(text="Config file opened")
            except:
                messagebox.showerror("Error", "Could not open config file")
        else:
            messagebox.showinfo("Info", "Configuration file will be created on first run")
    
    def _save_config(self):
        """Save configuration"""
        messagebox.showinfo("Info", "Configuration is saved automatically. Use Edit Config to modify.")
    
    # Diagnostics Methods
    def _run_diagnostics(self):
        """Run system diagnostics"""
        self.status_label.config(text="Running diagnostics...")
        
        try:
            python_exe = self._get_python_exe()
            result = subprocess.run(
                [python_exe, "-m", "unifiedjarvis.cli", "doctor"],
                cwd=Path(__file__).parent,
                capture_output=True,
                text=True
            )
            
            self.diagnostics_display.delete(1.0, tk.END)
            self.diagnostics_display.insert(tk.END, result.stdout)
            self.status_label.config(text="Diagnostics complete")
            
        except Exception as e:
            self.diagnostics_display.delete(1.0, tk.END)
            self.diagnostics_display.insert(tk.END, f"Error running diagnostics: {e}")
            self.status_label.config(text="Diagnostics failed")
    
    def _clear_diagnostics(self):
        """Clear diagnostics output"""
        self.diagnostics_display.delete(1.0, tk.END)
    
    # Process Monitoring
    def _monitor_process(self):
        """Monitor the running process"""
        if self.process:
            while self.process.poll() is None:
                # Check for new output
                try:
                    # Could read stdout/stderr here if needed
                    pass
                except:
                    pass
                import time
                time.sleep(1)
            
            # Process ended
            self.root.after(0, self._on_process_ended)
    
    def _on_process_ended(self):
        """Handle process ending"""
        self.process = None
        self.status_label.config(text="Process ended")
        messagebox.showinfo("Process Ended", "Voice mode has stopped")


def main():
    """Main entry point"""
    root = tk.Tk()
    app = UnifiedJarvisLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
