# core/gui_manager.py
import tkinter as tk
from tkinter import ttk, Canvas, simpledialog, messagebox
import math
import time
from datetime import datetime

class GUIManager:
    """Modern GUI manager for Hi Jamme Pro"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        self.root = None
        self.tabs = None
        self.current_theme = 'dark'
        
        # Animation state
        self.phase = 0
        self.wave_offset = 0
        self.listening = False
        self.replying = False
        self.error_flash = 0
        
        # GUI components
        self.canvas = None
        self.status_label = None
        self.log_widget = None
        self.memory_tree = None
        self.device_tree = None
        
    def run(self):
        """Start the GUI"""
        self.setup_gui()
        self.root.mainloop()
        
    def setup_gui(self):
        """Setup the main GUI window"""
        self.root = tk.Tk()
        self.root.title("Hi Jamme 2.0 Pro - AI Assistant")
        self.root.geometry("900x800")
        self.root.configure(bg=self.get_color('bg_primary'))
        self.root.resizable(True, True)
        
        # Set window icon if available
        try:
            self.root.iconbitmap("app_icon.ico")
        except:
            pass
            
        self.setup_tabs()
        self.setup_voice_tab()
        self.setup_devices_tab()
        self.setup_memory_tab()
        self.setup_settings_tab()  # Added settings tab
        
        # Start animation loop
        self.root.after(16, self.draw_animation)
        
    def get_color(self, color_name):
        """Get color based on theme and color name"""
        themes = {
            'dark': {
                'bg_primary': '#000000',
                'bg_secondary': '#0a0a0a',
                'accent_primary': '#00ff88',
                'accent_secondary': '#00aaff',
                'text_primary': '#ffffff',
                'text_secondary': '#cccccc',
                'error': '#ff3366',
                'success': '#00ff88'
            },
            'light': {
                'bg_primary': '#ffffff',
                'bg_secondary': '#f0f0f0',
                'accent_primary': '#0077cc',
                'accent_secondary': '#0099ff',
                'text_primary': '#000000',
                'text_secondary': '#333333',
                'error': '#cc0000',
                'success': '#007700'
            }
        }
        
        return themes[self.current_theme].get(color_name, '#000000')
        
    def setup_tabs(self):
        """Setup the tabbed interface"""
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.voice_tab = tk.Frame(self.tabs, bg=self.get_color('bg_primary'))
        self.devices_tab = tk.Frame(self.tabs, bg=self.get_color('bg_primary'))
        self.memory_tab = tk.Frame(self.tabs, bg=self.get_color('bg_primary'))
        self.settings_tab = tk.Frame(self.tabs, bg=self.get_color('bg_primary'))
        
        self.tabs.add(self.voice_tab, text="🎤 Voice Assistant")
        self.tabs.add(self.devices_tab, text="🏠 Smart Devices")
        self.tabs.add(self.memory_tab, text="🧠 Memory")
        self.tabs.add(self.settings_tab, text="⚙️ Settings")
        
    def setup_voice_tab(self):
        """Setup voice assistant tab with dynamic name"""
        # Header with dynamic name
        header = tk.Label(
            self.voice_tab,
            text=f"Hi, I'm {self.assistant.assistant_name}",
            font=("Segoe UI", 26, "bold"),
            fg=self.get_color('accent_primary'),
            bg=self.get_color('bg_primary')
        )
        header.pack(pady=25)
        
        # Voice visualization canvas
        self.canvas = Canvas(
            self.voice_tab,
            width=260,
            height=260,
            bg=self.get_color('bg_primary'),
            highlightthickness=0
        )
        self.canvas.pack(pady=15)
        
        # Status label with dynamic name
        self.status_label = tk.Label(
            self.voice_tab,
            text=f"Say 'Hi {self.assistant.assistant_name}'",
            font=("Segoe UI", 12),
            fg=self.get_color('accent_primary'),
            bg=self.get_color('bg_primary')
        )
        self.status_label.pack(pady=8)
        
        # Conversation log
        log_frame = tk.Frame(self.voice_tab, bg=self.get_color('bg_primary'))
        log_frame.pack(fill='both', expand=True, padx=30, pady=10)
        
        tk.Label(
            log_frame,
            text="Conversation Log",
            font=("Segoe UI", 12, "bold"),
            fg=self.get_color('accent_primary'),
            bg=self.get_color('bg_primary')
        ).pack(anchor='w')
        
        self.log_widget = tk.Text(
            log_frame,
            height=12,
            bg=self.get_color('bg_secondary'),
            fg=self.get_color('accent_primary'),
            font=("Consolas", 10),
            state="disabled",
            wrap=tk.WORD,
            relief='flat'
        )
        
        # Add scrollbar to log
        scrollbar = ttk.Scrollbar(log_frame, orient="vertical", command=self.log_widget.yview)
        self.log_widget.configure(yscrollcommand=scrollbar.set)
        
        self.log_widget.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
    def setup_devices_tab(self):
        """Setup smart devices tab"""
        # Header
        tk.Label(
            self.devices_tab,
            text="Smart Device Control Panel",
            font=("Segoe UI", 20, "bold"),
            fg=self.get_color('accent_primary'),
            bg=self.get_color('bg_primary')
        ).pack(pady=15)
        
        # Devices treeview
        tree_frame = tk.Frame(self.devices_tab, bg=self.get_color('bg_primary'))
        tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.device_tree = ttk.Treeview(
            tree_frame,
            columns=("status",),
            show="headings",
            height=12
        )
        self.device_tree.heading("status", text="Device Status")
        self.device_tree.column("status", anchor="center", width=300)
        
        # Add scrollbar to device tree
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.device_tree.yview)
        self.device_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        self.device_tree.pack(side='left', fill='both', expand=True)
        tree_scrollbar.pack(side='right', fill='y')
        
        # Control buttons
        btn_frame = tk.Frame(self.devices_tab, bg=self.get_color('bg_primary'))
        btn_frame.pack(pady=10)
        
        buttons = [
            ("🔛 TURN ON", self.turn_on_device, "#00aa55"),
            ("🔌 TURN OFF", self.turn_off_device, "#aa0000"),
            ("➕ ADD DEVICE", self.add_device, "#0044aa"),
            ("🗑️ REMOVE", self.remove_device, "#555555"),
            ("🔄 REFRESH", self.refresh_devices, "#0088aa")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(
                btn_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Segoe UI", 10, "bold"),
                width=12,
                relief='flat'
            )
            btn.grid(row=i//3, column=i%3, padx=5, pady=5)
            
    def setup_memory_tab(self):
        """Setup memory management tab"""
        # Header
        tk.Label(
            self.memory_tab,
            text="Memory & Knowledge Base",
            font=("Segoe UI", 20, "bold"),
            fg=self.get_color('accent_primary'),
            bg=self.get_color('bg_primary')
        ).pack(pady=15)
        
        # Status frame
        status_frame = tk.Frame(self.memory_tab, bg=self.get_color('bg_primary'))
        status_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(
            status_frame,
            text="🟢 Memory System: Active",
            font=("Segoe UI", 12, "bold"),
            fg=self.get_color('success'),
            bg=self.get_color('bg_primary')
        ).pack(side='left')
        
        # Control buttons
        control_frame = tk.Frame(self.memory_tab, bg=self.get_color('bg_primary'))
        control_frame.pack(fill='x', padx=20, pady=10)
        
        controls = [
            ("🔍 Search Memory", self.search_memory),
            ("📊 Memory Stats", self.show_memory_stats),
            ("🔄 Refresh", self.refresh_memory),
            ("🧹 Cleanup", self.cleanup_memory)
        ]
        
        for i, (text, command) in enumerate(controls):
            btn = tk.Button(
                control_frame,
                text=text,
                command=command,
                bg=self.get_color('accent_secondary'),
                fg="white",
                font=("Segoe UI", 10, "bold"),
                width=15,
                relief='flat'
            )
            btn.grid(row=0, column=i, padx=5)
            
        # Memory treeview
        tree_frame = tk.Frame(self.memory_tab, bg=self.get_color('bg_primary'))
        tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.memory_tree = ttk.Treeview(
            tree_frame,
            columns=("type", "time", "content"),
            show="headings",
            height=15
        )
        self.memory_tree.heading("type", text="Type")
        self.memory_tree.heading("time", text="Timestamp")
        self.memory_tree.heading("content", text="Content")
        self.memory_tree.column("type", width=120)
        self.memory_tree.column("time", width=150)
        self.memory_tree.column("content", width=400)
        
        # Add scrollbar to memory tree
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.memory_tree.yview)
        self.memory_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        self.memory_tree.pack(side='left', fill='both', expand=True)
        tree_scrollbar.pack(side='right', fill='y')
        
        # Bind selection event
        self.memory_tree.bind("<<TreeviewSelect>>", self.on_memory_select)

    def setup_settings_tab(self):
        """Setup settings tab for personalization"""
        # Header
        tk.Label(
            self.settings_tab,
            text="Personalization Settings",
            font=("Segoe UI", 20, "bold"),
            fg=self.get_color('accent_primary'),
            bg=self.get_color('bg_primary')
        ).pack(pady=15)
        
        # Current settings display
        current_frame = tk.Frame(self.settings_tab, bg=self.get_color('bg_primary'))
        current_frame.pack(fill='x', padx=20, pady=10)
        
        self.current_name_label = tk.Label(
            current_frame,
            text=f"Current Assistant: {self.assistant.assistant_name}",
            font=("Segoe UI", 12),
            fg=self.get_color('text_primary'),
            bg=self.get_color('bg_primary')
        )
        self.current_name_label.pack(anchor='w')
        
        self.current_location_label = tk.Label(
            current_frame,
            text=f"Current Location: {self.assistant.location}",
            font=("Segoe UI", 12),
            fg=self.get_color('text_primary'),
            bg=self.get_color('bg_primary')
        )
        self.current_location_label.pack(anchor='w')
        
        # Settings buttons
        btn_frame = tk.Frame(self.settings_tab, bg=self.get_color('bg_primary'))
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="✏️ Change Assistant Name",
            command=self.change_assistant_name,
            bg=self.get_color('accent_secondary'),
            fg="white",
            font=("Segoe UI", 11, "bold"),
            width=20,
            relief='flat'
        ).pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="📍 Change Location",
            command=self.change_location,
            bg=self.get_color('accent_secondary'),
            fg="white",
            font=("Segoe UI", 11, "bold"),
            width=20,
            relief='flat'
        ).pack(pady=10)
        
    def change_assistant_name(self):
        """Change assistant name from GUI"""
        new_name = simpledialog.askstring(
            "Change Assistant Name", 
            "Enter new assistant name:",
            initialvalue=self.assistant.assistant_name
        )
        
        if new_name and new_name.strip():
            self.assistant.assistant_name = new_name.strip()
            # Save to preferences if available
            if hasattr(self.assistant, 'save_preferences'):
                self.assistant.save_preferences()
            # Refresh GUI to show new name
            self.refresh_assistant_name()
            self.add_log_message(f"Assistant name changed to: {new_name}")
            
    def change_location(self):
        """Change location from GUI"""
        new_location = simpledialog.askstring(
            "Change Location", 
            "Enter your location (for weather):",
            initialvalue=self.assistant.location
        )
        
        if new_location and new_location.strip():
            self.assistant.location = new_location.strip()
            # Save to preferences if available
            if hasattr(self.assistant, 'save_preferences'):
                self.assistant.save_preferences()
            # Update display
            self.current_location_label.config(text=f"Current Location: {self.assistant.location}")
            self.add_log_message(f"Location changed to: {new_location}")
        
    def refresh_assistant_name(self):
        """Refresh assistant name in GUI"""
        # Update voice tab header
        for widget in self.voice_tab.winfo_children():
            if isinstance(widget, tk.Label) and "Hi, I'm" in widget.cget('text'):
                widget.config(text=f"Hi, I'm {self.assistant.assistant_name}")
                
        # Update status label
        if self.status_label:
            self.status_label.config(text=f"Say 'Hi {self.assistant.assistant_name}'")
            
        # Update settings tab
        if hasattr(self, 'current_name_label'):
            self.current_name_label.config(text=f"Current Assistant: {self.assistant.assistant_name}")
        
    def draw_animation(self):
        """Draw voice visualization animation"""
        if not self.canvas:
            return
            
        self.canvas.delete("all")
        cx, cy = 130, 130
        r = 75
        
        # Draw base circle
        self.canvas.create_oval(
            cx-r, cy-r, cx+r, cy+r,
            fill=self.get_color('bg_secondary'),
            outline=self.get_color('accent_primary'),
            width=5
        )
        
        # Draw voice lines
        for i in range(8):
            y = cy - 45 + i * 13
            self.canvas.create_line(
                cx-35, y, cx+35, y,
                fill=self.get_color('accent_primary'),
                width=2
            )
            
        # Error flash
        if self.error_flash > 0:
            alpha = self.error_flash / 20
            self.canvas.create_oval(
                cx-r*2*alpha, cy-r*2*alpha,
                cx+r*2*alpha, cy+r*2*alpha,
                outline=self.get_color('error'),
                width=4
            )
            self.error_flash -= 1
            
        # Animation states
        if self.listening:
            self.wave_listening(cx, cy, r)
        elif self.replying:
            self.ring_replying(cx, cy, r)
        else:
            self.pulse_idle(cx, cy, r)
            
        self.root.after(16, self.draw_animation)
        
    def pulse_idle(self, cx, cy, r):
        """Idle pulse animation"""
        breath = 0.5 + 0.5 * math.sin(self.phase * 0.03)
        radius = r + breath * 50
        self.canvas.create_oval(
            cx-radius, cy-radius, cx+radius, cy+radius,
            outline=self.get_color('accent_primary'),
            width=4,
            stipple="gray12"
        )
        self.phase += 1
        
    def wave_listening(self, cx, cy, r):
        """Listening wave animation"""
        self.wave_offset += 0.18
        for i in range(6):
            offset = self.wave_offset + i * 1.3
            radius = (offset % 5) * 28
            alpha = 1 - (offset % 5) / 5
            if alpha > 0:
                self.canvas.create_oval(
                    cx-radius, cy-radius, cx+radius, cy+radius,
                    outline=self.get_color('accent_secondary'),
                    width=3,
                    dash=(6, 6)
                )
                
    def ring_replying(self, cx, cy, r):
        """Replying ring animation"""
        t = time.time()
        for i in range(5):
            pulse = (t * 9 + i * 35) % 110
            radius = pulse
            alpha = 1 - pulse / 110
            if alpha > 0:
                self.canvas.create_oval(
                    cx-radius, cy-radius, cx+radius, cy+radius,
                    outline=self.get_color('accent_primary'),
                    width=3
                )
                
    def set_listening_state(self, listening):
        """Set listening state with dynamic name"""
        self.listening = listening
        self.replying = False
        status_text = "Listening..." if listening else f"Say 'Hi {self.assistant.assistant_name}'"
        status_color = self.get_color('accent_secondary') if listening else self.get_color('accent_primary')
        
        if self.status_label:
            self.status_label.config(text=status_text, fg=status_color)
            
    def set_speaking_state(self, speaking):
        """Set speaking state with dynamic name"""
        self.replying = speaking
        self.listening = False
        status_text = "Speaking..." if speaking else f"Say 'Hi {self.assistant.assistant_name}'"
        
        if self.status_label:
            self.status_label.config(text=status_text, fg=self.get_color('accent_primary'))
            
    def add_log_message(self, message):
        """Add message to conversation log"""
        if not self.log_widget:
            return
            
        self.log_widget.config(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_widget.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_widget.see(tk.END)
        self.log_widget.config(state="disabled")
        
    def refresh_devices(self):
        """Refresh devices display"""
        if not self.device_tree:
            return
            
        self.device_tree.delete(*self.device_tree.get_children())
        
        if hasattr(self.assistant.features['smart_home'], 'devices'):
            devices = self.assistant.features['smart_home'].devices
            for name, status in devices.items():
                status_icon = "🟢" if status == "ON" else "🔴"
                self.device_tree.insert("", tk.END, values=(f"{status_icon} {name} - {status}",))
                
    def refresh_memory(self):
        """Refresh memory display"""
        if not self.memory_tree:
            return
            
        self.memory_tree.delete(*self.memory_tree.get_children())
        
        # Check if memory system is available
        if hasattr(self.assistant, 'memory') and hasattr(self.assistant.memory, 'get_recent_memories'):
            try:
                memories = self.assistant.memory.get_recent_memories(20)
                for memory in memories:
                    content_preview = memory['content'][:80] + "..." if len(memory['content']) > 80 else memory['content']
                    timestamp = memory['timestamp'][:19] if isinstance(memory['timestamp'], str) else str(memory['timestamp'])[:19]
                    
                    self.memory_tree.insert("", tk.END, values=(
                        memory.get('memory_type', 'Unknown'),
                        timestamp,
                        content_preview
                    ))
            except Exception as e:
                self.memory_tree.insert("", tk.END, values=("Error", "N/A", f"Failed to load memories: {str(e)}"))
        else:
            self.memory_tree.insert("", tk.END, values=("Info", "N/A", "Memory system not available"))
            
    def search_memory(self):
        """Search memory dialog"""
        query = simpledialog.askstring("Search Memory", "Enter search query:")
        if query:
            # Implementation would search memories and update display
            if hasattr(self.assistant, 'memory') and hasattr(self.assistant.memory, 'search_memories'):
                try:
                    results = self.assistant.memory.search_memories(query, limit=10)
                    self.memory_tree.delete(*self.memory_tree.get_children())
                    for memory in results:
                        content_preview = memory['content'][:80] + "..." if len(memory['content']) > 80 else memory['content']
                        timestamp = memory['timestamp'][:19] if isinstance(memory['timestamp'], str) else str(memory['timestamp'])[:19]
                        
                        self.memory_tree.insert("", tk.END, values=(
                            memory.get('memory_type', 'Unknown'),
                            timestamp,
                            content_preview
                        ))
                except Exception as e:
                    messagebox.showerror("Search Error", f"Failed to search memories: {str(e)}")
            else:
                messagebox.showinfo("Search", "Memory search feature not available")
                
    def show_memory_stats(self):
        """Show memory statistics"""
        if hasattr(self.assistant, 'memory') and hasattr(self.assistant.memory, 'get_memory_statistics'):
            try:
                stats = self.assistant.memory.get_memory_statistics()
                messagebox.showinfo(
                    "Memory Statistics",
                    f"Total Memories: {stats.get('total_memories', 'N/A')}\n"
                    f"Memory Types: {', '.join(stats.get('memory_types', []))}\n"
                    f"Date Range: {stats.get('oldest_memory', 'N/A')} to {stats.get('newest_memory', 'N/A')}"
                )
            except Exception as e:
                messagebox.showerror("Stats Error", f"Could not load statistics: {str(e)}")
        else:
            messagebox.showinfo("Memory System", "Memory statistics not available")
            
    def cleanup_memory(self):
        """Cleanup old memories"""
        result = messagebox.askyesno(
            "Cleanup Memory",
            "This will remove memories older than 1 year. Continue?"
        )
        if result and hasattr(self.assistant, 'memory') and hasattr(self.assistant.memory, 'cleanup_old_memories'):
            try:
                deleted = self.assistant.memory.cleanup_old_memories(365)
                messagebox.showinfo("Cleanup Complete", f"Removed {deleted} old memories")
                self.refresh_memory()
            except Exception as e:
                messagebox.showerror("Cleanup Error", f"Failed to cleanup memories: {str(e)}")
        elif result:
            messagebox.showinfo("Cleanup", "Memory cleanup feature not available")
            
    def on_memory_select(self, event):
        """Handle memory selection"""
        selection = self.memory_tree.selection()
        if selection:
            item = self.memory_tree.item(selection[0])
            values = item['values']
            # Show detailed view in a messagebox or separate window
            messagebox.showinfo(
                "Memory Details",
                f"Type: {values[0]}\nTime: {values[1]}\nContent: {values[2]}"
            )
        
    def turn_on_device(self):
        """Turn on selected device"""
        self.control_device('ON')
        
    def turn_off_device(self):
        """Turn off selected device"""
        self.control_device('OFF')
        
    def control_device(self, action):
        """Control selected device"""
        selection = self.device_tree.focus()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a device first")
            return
            
        try:
            item_text = self.device_tree.item(selection, "values")[0]
            name = item_text.split(" - ")[0].split(" ")[-1]
            
            if hasattr(self.assistant.features['smart_home'], 'control_device'):
                result = self.assistant.features['smart_home'].control_device(name, action)
                self.add_log_message(result)
                self.refresh_devices()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to control device: {e}")
            
    def add_device(self):
        """Add new device"""
        name = simpledialog.askstring("Add Device", "Enter device name:")
        if name and name.strip():
            name = name.strip().title()
            if hasattr(self.assistant.features['smart_home'], 'add_device'):
                result = self.assistant.features['smart_home'].add_device(name)
                self.add_log_message(result)
                self.refresh_devices()
                
    def remove_device(self):
        """Remove selected device"""
        selection = self.device_tree.focus()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a device to remove")
            return
            
        try:
            item_text = self.device_tree.item(selection, "values")[0]
            name = item_text.split(" - ")[0].split(" ")[-1]
            
            if messagebox.askyesno("Remove Device", f"Remove device '{name}'?"):
                if hasattr(self.assistant.features['smart_home'], 'remove_device'):
                    result = self.assistant.features['smart_home'].remove_device(name)
                    self.add_log_message(result)
                    self.refresh_devices()
                    
        except Exception as e:
            messagebox.showerror("Error", f"Failed to remove device: {e}")
            
    def show_error(self, message):
        """Show error message"""
        self.error_flash = 20
        messagebox.showerror("Error", message)
        
    def show_info(self, message):
        """Show info message"""
        messagebox.showinfo("Information", message)