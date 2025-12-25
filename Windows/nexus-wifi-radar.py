#!/usr/bin/env python3
"""
WiFi Network Scanner - CYBERPUNK EDITION
Uses Windows native WiFi API (netsh)
Neon effects, animated radar, signal graphs
"""
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import time
import math
import re
from datetime import datetime
from collections import defaultdict
try:
    import winsound
except:
    winsound = None

class WiFiScanner:
    def __init__(self, root):
        self.root = root
        self.root.title("🔍 NEXUS WiFi Radar 🔍")
        self.root.geometry("1400x900")  # Larger window to fill more space
        self.root.configure(bg="#000000")  # Pure black background
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Load custom window icon
        try:
            import os
            # Try to find icon file (works in both source and compiled exe)
            icon_path = None
            for possible_path in [
                os.path.join(os.path.dirname(__file__), 'nexus_icon.ico'),
                'nexus_icon.ico',
                os.path.join(os.path.expanduser('~'), 'NEXUS-WiFi-Radar', 'nexus_icon.ico')
            ]:
                if os.path.exists(possible_path):
                    icon_path = possible_path
                    break
            
            if icon_path:
                self.root.iconbitmap(icon_path)
        except Exception as e:
            pass  # Icon not critical
        
        # Set Windows taskbar ID for proper branding
        try:
            import ctypes
            myappid = 'nexus.wifi.radar'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except:
            pass
        
        self.networks = {}
        self.is_scanning = False
        self.scan_thread = None
        self.packet_count = 0
        self.update_interval = 50  # 20 FPS - balance between smooth animation and responsiveness
        self.rotation_angle = 0  # For animated radar
        self.signal_history = defaultdict(list)
        self.wave_intensity = 1.0  # Volume control for waves
        self.effects_enabled = True  # Toggle cyberpunk effects
        self.effects_speed = 1.0  # Speed multiplier for animations (0.5 = half speed, 2.0 = double)
        self.audio_thread = None
        self.selected_network = None  # Currently listening to
        self.audio_playing = False
        self.radar_zoom = 1.0  # Zoom level for radar (1.0 = default)
        self.network_positions = {}  # Cache for click detection
        self.zoom_label = None  # Will be set in UI init
        self.last_netsh_output = ""  # Store raw netsh output for debugging
        self.radar_pan_x = 0  # Pan offset X
        self.radar_pan_y = 0  # Pan offset Y
        self.radar_drag_start = None  # For drag detection
        self.ssid_to_bssid = {}  # Map display names to BSSID for audio selection
        self.is_muted = False  # Mute toggle
        
        # CYBERDECK FEATURES
        self.event_log = []  # List of (timestamp, event_type, message) tuples
        self.max_log_events = 100  # Keep last 100 events
        self.threat_level = 0  # 0=SAFE, 1=WARNING, 2=CRITICAL
        self.threat_counter = 0  # Animation counter for threat indicator
        self.critical_networks_count = 0  # Count of networks with critical vulnerabilities
        self.audio_freq_visualizer = []  # Frequency bar heights for visualizer
        self.vulnerability_cache = {}  # Cache of vulnerability analysis per network BSSID
        self.vuln_display_cache_key = None  # Cache key to detect when networks changed
        self.last_event_log_count = 0  # Cache last event log size to detect changes
        
        # Animation timers for holographic effects
        self.breathe_phase = 0
        self.glitch_counter = 0
        self.scan_spinner = 0  # Rotating scan indicator
        self.stats_pulse = 0  # Pulsing stats tab animation
        self.alert_flash = 0  # Critical alert flash counter
        self.danger_pulse = 0  # Pulsing danger zone animation
        self.scanline_phase = 0  # CRT scanline effect
        self.color_cycle = 0  # Color cycling animation
        self.digital_glitch = 0  # Digital corruption effect
        
        # UI COLOR PROFILES - Full theme system
        self.current_profile = "neon_green"
        self.ui_themes = {
            "neon_green": {
                "name": "🟢 NEON GREEN",
                "bg_main": "#000000",
                "bg_panel": "#0a0e27",
                "text_primary": "#00ff00",
                "text_secondary": "#00ffff",
                "text_accent": "#ff00ff",
                "button_primary": "#00ff00",
                "button_secondary": "#00ffff",
                "button_accent": "#ff00ff",
                "border_color": "#00ff00",
                "radar_bg": "#0f1620",
                "grid_color": "#0a2a2a"
            },
            "neon_cyan": {
                "name": "🔵 NEON CYAN",
                "bg_main": "#000000",
                "bg_panel": "#0a1f2a",
                "text_primary": "#00ffff",
                "text_secondary": "#0099ff",
                "text_accent": "#00ff88",
                "button_primary": "#00ffff",
                "button_secondary": "#0099ff",
                "button_accent": "#00ff88",
                "border_color": "#00ffff",
                "radar_bg": "#051a2a",
                "grid_color": "#0a1f2a"
            },
            "neon_purple": {
                "name": "🟣 NEON PURPLE",
                "bg_main": "#000000",
                "bg_panel": "#2a0a2a",
                "text_primary": "#ff00ff",
                "text_secondary": "#ff00aa",
                "text_accent": "#aa00ff",
                "button_primary": "#ff00ff",
                "button_secondary": "#ff00aa",
                "button_accent": "#aa00ff",
                "border_color": "#ff00ff",
                "radar_bg": "#1a052a",
                "grid_color": "#2a0a2a"
            },
            "neon_red": {
                "name": "🔴 NEON RED",
                "bg_main": "#000000",
                "bg_panel": "#2a0a0a",
                "text_primary": "#ff0000",
                "text_secondary": "#ff5500",
                "text_accent": "#ffff00",
                "button_primary": "#ff0000",
                "button_secondary": "#ff5500",
                "button_accent": "#ffff00",
                "border_color": "#ff0000",
                "radar_bg": "#150505",
                "grid_color": "#2a0a0a"
            },
            "neon_pink": {
                "name": "💗 NEON PINK",
                "bg_main": "#000000",
                "bg_panel": "#2a0a20",
                "text_primary": "#ff0088",
                "text_secondary": "#ff3388",
                "text_accent": "#ffaa00",
                "button_primary": "#ff0088",
                "button_secondary": "#ff3388",
                "button_accent": "#ffaa00",
                "border_color": "#ff0088",
                "radar_bg": "#1a050f",
                "grid_color": "#2a0a20"
            },
            "sleek_pro": {
                "name": "⚫ SLEEK PRO",
                "bg_main": "#0a0a0a",
                "bg_panel": "#1a1a1a",
                "text_primary": "#e0e0e0",
                "text_secondary": "#b0b0b0",
                "text_accent": "#00ccff",
                "button_primary": "#333333",
                "button_secondary": "#404040",
                "button_accent": "#00ccff",
                "border_color": "#00ccff",
                "radar_bg": "#111111",
                "grid_color": "#222222"
            }
        }
        
        # MATRIX DATA RAIN - Flowing cyberpunk text overlay on radar
        self.matrix_chars = []  # Currently falling characters
        self.matrix_counter = 0  # Frame counter for updates
        self.matrix_data_pool = []  # Pool of network data to display
        self.matrix_columns = []  # Organized columns for smooth flow
        
        # THREAT MONITORING SYSTEM
        self.previous_networks = {}  # Track networks from last scan
        self.alert_history = []  # List of detected threats
        self.whitelisted = set()  # Known good networks (by BSSID)
        self.hidden_devices = set()  # BSSIDs of your own devices to hide from display
        self.threat_alert_active = False  # Is alert currently playing
        self.border_flash = 0  # For red border flash effect
        
        # PERFORMANCE OPTIMIZATION
        self.last_report_update = 0  # Throttle expensive security report generation
        self.report_update_interval = 2.0  # Generate report every 2 seconds max
        
        # HEATMAP VISUALIZATION
        self.show_heatmap = False  # Toggle heatmap display
        self.heatmap_selected_network = None  # Show heatmap for specific network or all
        
        # CYBERPUNK HEADER - MORE AGGRESSIVE STYLING
        header = tk.Frame(self.root, bg="#000000", height=80, relief="raised", bd=3)
        header.pack(fill="x", pady=(0, 3))
        
        # Add border effect with labels
        border_top = tk.Label(header, text="█" * 300, font=("Courier New", 3), fg="#ff00ff", bg="#000000")
        border_top.pack()
        
        header_text = tk.Label(header, text="⚡ NEXUS // WIFI SCANNER // NIGHT CITY ⚡", 
                               font=("Courier New", 20, "bold"), 
                               fg="#00ffff", bg="#000000", padx=10, pady=3)
        header_text.pack(pady=2)
        
        # Glitch effect on title - applies scanline distortion
        def update_header_glitch():
            glitch_effect = " ░ " if self.glitch_counter % 15 < 3 else "   "
            header_text.config(text=f"⚡ NEXUS{glitch_effect}// WIFI SCANNER // NIGHT CITY ⚡")
        
        # Store header update for animation
        self.header_text = header_text
        
        header_text2 = tk.Label(header, text="[ SIGNAL DETECTION ARRAY ] [ SONAR ACTIVE ] [ CYBER MODE ] [ V7.3.1-NEXUS ]", 
                               font=("Courier New", 10), 
                               fg="#ff00ff", bg="#000000")
        header_text2.pack(pady=2)
        
        border_bottom = tk.Label(header, text="█" * 300, font=("Courier New", 3), fg="#ff00ff", bg="#000000")
        border_bottom.pack()
        
        # Main container with border effect
        main_frame = tk.Frame(self.root, bg="#000000")
        main_frame.pack(fill="both", expand=True, padx=3, pady=3)
        
        # MATRIX DATA RAIN CANVAS - In the black gap between title and radar
        self.matrix_canvas = tk.Canvas(self.root, bg="#000000", height=250, highlightthickness=0)
        self.matrix_canvas.pack(fill="both", expand=True, padx=3, pady=(0, 3))
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=3, pady=3)
        
        # STYLE THE NOTEBOOK WITH NEON COLORS
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background='#000000', borderwidth=2)
        style.configure('TNotebook.Tab', padding=[40, 12], font=("Courier New", 11, "bold"))
        style.map('TNotebook.Tab', background=[('selected', '#ff00ff'), ('!selected', '#1a0033')],
                  foreground=[('selected', '#000000'), ('!selected', '#00ffff')])
        
        # Radar tab with dark background
        radar_frame = ttk.Frame(self.notebook, style='TFrame')
        self.notebook.add(radar_frame, text="🎯 RADAR  ")
        
        # Zoom controls for radar - NEON STYLED
        zoom_ctrl = tk.Frame(radar_frame, bg="#0f1620", relief="raised", bd=2)
        zoom_ctrl.pack(fill="x", padx=3, pady=3)
        
        zoom_label_l = tk.Label(zoom_ctrl, text="║ 🔍 ZOOM", font=("Courier New", 10, "bold"), 
                                fg="#00ffff", bg="#0f1620")
        zoom_label_l.pack(side="left", padx=8, pady=5)
        
        self.zoom_label = tk.Label(zoom_ctrl, text="1.0x", font=("Courier New", 10, "bold"),
                                    fg="#ff00ff", bg="#0f1620", width=6)
        self.zoom_slider = ttk.Scale(zoom_ctrl, from_=0.5, to=3.0, orient="horizontal",
                                     command=self.on_zoom_change, length=200)
        self.zoom_slider.set(1.0)
        self.zoom_slider.pack(side="left", padx=5)
        self.zoom_label.pack(side="left", padx=5)
        
        help_text = tk.Label(zoom_ctrl, text="║ ← CLICK NETWORKS FOR DETAILS → DRAG TO PAN ║", 
                            font=("Courier New", 8), fg="#00ff88", bg="#0f1620")
        help_text.pack(side="left", padx=(20, 5))
        
        # Heatmap toggle button
        self.btn_heatmap = tk.Button(zoom_ctrl, text="🔥 HEATMAP", command=self.toggle_heatmap,
                                     bg="#ff6600", fg="#000000", font=("Courier New", 9, "bold"),
                                     relief="raised", bd=2, padx=8, pady=2)
        self.btn_heatmap.pack(side="left", padx=5)
        
        # Heatmap network selector
        hm_label = tk.Label(zoom_ctrl, text="║ SELECT NETWORK:", font=("Courier New", 8, "bold"),
                           fg="#00ff88", bg="#0f1620")
        hm_label.pack(side="left", padx=5)
        
        self.heatmap_network_select = ttk.Combobox(zoom_ctrl, state="readonly", width=20, font=("Courier New", 8))
        self.heatmap_network_select.pack(side="left", padx=2)
        self.heatmap_network_select.bind("<<ComboboxSelected>>", self.on_heatmap_network_select)
        
        self.radar_canvas = tk.Canvas(radar_frame, bg="#0f1620", highlightthickness=0)
        self.radar_canvas.pack(fill="both", expand=True)
        self.radar_canvas.bind("<Button-1>", self.on_radar_click)
        self.radar_canvas.bind("<B1-Motion>", self.on_radar_drag)
        self.radar_canvas.bind("<ButtonRelease-1>", self.on_radar_release)
        self.radar_canvas.bind("<MouseWheel>", self.on_radar_scroll)
        self.radar_canvas.bind("<Button-4>", self.on_radar_scroll)  # Linux scroll up
        self.radar_canvas.bind("<Button-5>", self.on_radar_scroll)  # Linux scroll down
        
        # List tab with neon styling - CLEAN LAYOUT
        list_frame = ttk.Frame(self.notebook)
        self.notebook.add(list_frame, text="📡 NETWORKS ")
        cols = ("TYPE", "Network", "SIGNAL", "DISTANCE")
        self.tree = ttk.Treeview(list_frame, columns=cols, height=20, show="headings")
        col_widths = [90, 400, 130, 100]
        for col, w in zip(cols, col_widths):
            self.tree.column(col, width=w)
            self.tree.heading(col, text=col)
        
        # Style the treeview
        style.configure("Treeview", background="#1a1f3a", foreground="#00ffff", 
                       fieldbackground="#1a1f3a", borderwidth=1)
        style.map('Treeview', background=[('selected', '#ff00ff')])
        style.configure("Treeview.Heading", background="#0f1620", foreground="#00ff88", 
                       borderwidth=2, relief="raised")
        
        sb = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        
        # Right-click context menu to hide networks
        self.tree.bind("<Button-3>", self.show_network_context_menu)
        
        # SECURITY AUDIT TAB - Vulnerability detection and risk analysis
        security_frame = ttk.Frame(self.notebook)
        self.notebook.add(security_frame, text="🛡️ SECURITY AUDIT")
        
        # Security report with scrolling
        security_scroll = ttk.Scrollbar(security_frame)
        security_scroll.pack(side="right", fill="y")
        
        self.security_text = tk.Text(security_frame, bg="#0a0e27", fg="#00ff00", 
                                     yscrollcommand=security_scroll.set, 
                                     font=("Courier New", 9), wrap="word", state="disabled")
        self.security_text.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        security_scroll.config(command=self.security_text.yview)
        
        # ACTIVITY MONITOR TAB - Real-time network activity alerts
        threat_frame = ttk.Frame(self.notebook)
        self.notebook.add(threat_frame, text="🔔 ACTIVITY MONITOR")
        
        # Threat alert display
        threat_scroll = ttk.Scrollbar(threat_frame)
        threat_scroll.pack(side="right", fill="y")
        
        self.threat_text = tk.Text(threat_frame, bg="#000000", fg="#ff0000", 
                                   yscrollcommand=threat_scroll.set, 
                                   font=("Courier New", 10, "bold"), wrap="word", state="disabled")
        self.threat_text.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        threat_scroll.config(command=self.threat_text.yview)
        
        # Configure threat text tags for color coding
        self.threat_text.tag_config("critical", foreground="#ff0000", background="#330000")
        self.threat_text.tag_config("header", foreground="#ff00ff", background="#000000")
        self.threat_text.tag_config("info", foreground="#00ffff", background="#000000")
        self.threat_text.tag_config("timestamp", foreground="#ffff00", background="#000000")
        self.threat_text.tag_config("action", foreground="#00ff00", background="#000000")
        
        # STATISTICS TAB - Aggregate network analysis
        stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(stats_frame, text="📊 STATISTICS")
        
        # Statistics display with scrolling
        stats_scroll = ttk.Scrollbar(stats_frame)
        stats_scroll.pack(side="right", fill="y")
        
        self.stats_display = tk.Text(stats_frame, bg="#0a0e27", fg="#00ff00", 
                                     yscrollcommand=stats_scroll.set, 
                                     font=("Courier New", 9), wrap="word", state="disabled")
        self.stats_display.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        stats_scroll.config(command=self.stats_display.yview)
        
        # Configure stats text tags for color coding
        self.stats_display.tag_config("header", foreground="#00ffff", font=("Courier New", 10, "bold"))
        self.stats_display.tag_config("subheader", foreground="#ff00ff", font=("Courier New", 9, "bold"))
        self.stats_display.tag_config("secure", foreground="#00ff00")
        self.stats_display.tag_config("warning", foreground="#ffff00")
        self.stats_display.tag_config("critical", foreground="#ff0000")
        self.stats_display.tag_config("info", foreground="#00ffff")
        
        # VULNERABILITY ANALYZER TAB - Detailed threat breakdown
        vuln_frame = ttk.Frame(self.notebook)
        self.notebook.add(vuln_frame, text="⚔️ VULNERABILITIES")
        
        vuln_scroll = ttk.Scrollbar(vuln_frame)
        vuln_scroll.pack(side="right", fill="y")
        
        self.vuln_display = tk.Text(vuln_frame, bg="#0a0e27", fg="#00ff00", 
                                    yscrollcommand=vuln_scroll.set, 
                                    font=("Courier New", 8), wrap="word", state="disabled")
        self.vuln_display.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        vuln_scroll.config(command=self.vuln_display.yview)
        
        # Configure vulnerability text tags
        self.vuln_display.tag_config("header", foreground="#ff0000", font=("Courier New", 10, "bold"))
        self.vuln_display.tag_config("critical", foreground="#ff0000", font=("Courier New", 9, "bold"))
        self.vuln_display.tag_config("warning", foreground="#ffff00")
        self.vuln_display.tag_config("info", foreground="#00ffff")
        self.vuln_display.tag_config("secure", foreground="#00ff00")
        
        # EVENT LOG TAB - Cyberdeck-style logging
        event_frame = ttk.Frame(self.notebook)
        self.notebook.add(event_frame, text="📝 EVENT LOG")
        
        event_scroll = ttk.Scrollbar(event_frame)
        event_scroll.pack(side="right", fill="y")
        
        self.event_display = tk.Text(event_frame, bg="#0a0e27", fg="#00ff00", 
                                     yscrollcommand=event_scroll.set, 
                                     font=("Courier New", 8), wrap="word", state="disabled")
        self.event_display.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        event_scroll.config(command=self.event_display.yview)
        
        # Configure event log text tags
        self.event_display.tag_config("header", foreground="#00ffff", font=("Courier New", 9, "bold"))
        self.event_display.tag_config("warning", foreground="#ffff00")
        self.event_display.tag_config("critical", foreground="#ff0000")
        self.event_display.tag_config("info", foreground="#00ff00")
        
        # UI THEME SELECTOR - COMPACT ROW (SMALL BUTTONS)
        theme_row = tk.Frame(self.root, bg="#000000", relief="raised", bd=2)
        theme_row.pack(fill="x", padx=3, pady=2)
        
        theme_title = tk.Label(theme_row, text="🎨 PROFILE:", font=("Courier New", 8, "bold"),
                              fg="#00ffff", bg="#000000", padx=5)
        theme_title.pack(side="left", padx=2, pady=2)
        
        # Create SMALL buttons for each profile
        self.profile_var = tk.StringVar(value="neon_green")
        profiles = [
            ("GREEN", "neon_green", "#00ff00"),
            ("CYAN", "neon_cyan", "#00ffff"),
            ("PURPLE", "neon_purple", "#ff00ff"),
            ("RED", "neon_red", "#ff0000"),
            ("PINK", "neon_pink", "#ff0088"),
            ("PRO", "sleek_pro", "#00ccff")
        ]
        
        self.profile_buttons = {}
        for btn_text, profile_id, color in profiles:
            btn = tk.Button(theme_row, text=btn_text, command=lambda p=profile_id: self.apply_profile_button(p),
                          bg=color, fg="#000000", font=("Courier New", 7, "bold"),
                          relief="raised", bd=1, padx=4, pady=1)
            btn.pack(side="left", padx=1, pady=1)
            self.profile_buttons[profile_id] = btn
        
        # Highlight the current profile button
        self.profile_buttons["neon_green"].config(relief="sunken", bd=2)
        
        # CYBERDECK THREAT INDICATOR ROW
        threat_row = tk.Frame(self.root, bg="#000000", relief="raised", bd=2)
        threat_row.pack(fill="x", padx=3, pady=2)
        
        # Threat level display
        threat_label = tk.Label(threat_row, text="🚨 THREAT LEVEL:", font=("Courier New", 9, "bold"),
                               fg="#ffff00", bg="#000000")
        threat_label.pack(side="left", padx=5, pady=3)
        
        self.threat_indicator = tk.Label(threat_row, text="[ SAFE ]", font=("Courier New", 11, "bold"),
                                         fg="#00ff00", bg="#000000", width=15)
        self.threat_indicator.pack(side="left", padx=5, pady=3)
        
        # Critical networks counter
        self.critical_label = tk.Label(threat_row, text="CRITICAL: 0", font=("Courier New", 8, "bold"),
                                      fg="#ff0000", bg="#000000")
        self.critical_label.pack(side="left", padx=10, pady=3)
        
        # Audio visualizer frame
        viz_label = tk.Label(threat_row, text="🔊 AUDIO:", font=("Courier New", 8, "bold"),
                            fg="#00ffff", bg="#000000")
        viz_label.pack(side="left", padx=5, pady=3)
        
        # Mini frequency visualizer (5 bars)
        self.visualizer_canvas = tk.Canvas(threat_row, bg="#0a0e27", width=80, height=20, highlightthickness=0)
        self.visualizer_canvas.pack(side="left", padx=3, pady=3)
        
        # CYBERPUNK CONTROLS - NEON STYLING
        ctrl = tk.Frame(self.root, bg="#000000", relief="raised", bd=2)
        ctrl.pack(fill="x", padx=3, pady=3)
        
        # Left side buttons
        left_ctrl = tk.Frame(ctrl, bg="#000000")
        left_ctrl.pack(side="left", padx=3, pady=3)
        
        self.btn_start = tk.Button(left_ctrl, text="▶ INITIATE", command=self.start_scan,
                                   bg="#00ff00", fg="#000000", font=("Courier New", 10, "bold"),
                                   relief="raised", bd=2, padx=10, pady=5)
        self.btn_start.pack(side="left", padx=3)
        
        self.btn_stop = tk.Button(left_ctrl, text="⏹ HALT", command=self.stop_scan, state="disabled",
                                  bg="#ff0088", fg="#000000", font=("Courier New", 10, "bold"),
                                  relief="raised", bd=2, padx=10, pady=5)
        self.btn_stop.pack(side="left", padx=3)
        
        # Middle controls
        mid_ctrl = tk.Frame(ctrl, bg="#000000")
        mid_ctrl.pack(side="left", padx=10, pady=3, expand=True)
        
        self.btn_export = tk.Button(mid_ctrl, text="💾 EXPORT", command=self.export_csv,
                                    bg="#00ffff", fg="#000000", font=("Courier New", 10, "bold"),
                                    relief="raised", bd=2, padx=8)
        self.btn_export.pack(side="left", padx=3)
        
        self.btn_reset = tk.Button(mid_ctrl, text="⟲ RESET", command=self.clear_data,
                                   bg="#ffff00", fg="#000000", font=("Courier New", 10, "bold"),
                                   relief="raised", bd=2, padx=8)
        self.btn_reset.pack(side="left", padx=3)
        
        self.btn_debug = tk.Button(mid_ctrl, text="🔧 DEBUG", command=self.show_netsh_output,
                                   bg="#ff00ff", fg="#000000", font=("Courier New", 10, "bold"),
                                   relief="raised", bd=2, padx=8)
        self.btn_debug.pack(side="left", padx=3)
        
        self.btn_security = tk.Button(mid_ctrl, text="🛡️ EXPORT SECURITY REPORT", 
                                      command=self.export_security_report_html,
                                      bg="#ff6600", fg="#000000", font=("Courier New", 10, "bold"),
                                      relief="raised", bd=2, padx=8)
        self.btn_security.pack(side="left", padx=3)
        
        # Right side - Wave intensity
        right_ctrl = tk.Frame(ctrl, bg="#000000")
        right_ctrl.pack(side="right", padx=3, pady=3)
        
        wave_label = tk.Label(right_ctrl, text="🌊 INTENSITY:", font=("Courier New", 9, "bold"),
                             fg="#00ffff", bg="#000000")
        wave_label.pack(side="left", padx=5)
        
        # Create label FIRST before slider so callback doesn't fail
        self.wave_label = tk.Label(right_ctrl, text="50%", font=("Courier New", 9, "bold"),
                                  fg="#ff00ff", bg="#000000", width=5)
        self.wave_label.pack(side="left", padx=5)
        
        # Now create slider with callback
        self.wave_slider = ttk.Scale(right_ctrl, from_=0, to=100, orient="horizontal",
                                    command=self.set_wave_intensity, length=150)
        self.wave_slider.set(50)
        self.wave_slider.pack(side="left", padx=5)
        
        # Mute button
        self.btn_mute = tk.Button(right_ctrl, text="🔊 MUTE", command=self.toggle_mute,
                                  bg="#ff6600", fg="#000000", font=("Courier New", 9, "bold"),
                                  relief="raised", bd=2, padx=8, pady=3)
        self.btn_mute.pack(side="left", padx=3)
        
        # EFFECTS CONTROL PANEL
        effects_ctrl = tk.Frame(ctrl, bg="#000000")
        effects_ctrl.pack(side="left", padx=10, pady=3)
        
        # Effects toggle
        self.effects_var = tk.BooleanVar(value=True)
        self.btn_effects = tk.Checkbutton(effects_ctrl, text="⚡ EFFECTS", variable=self.effects_var,
                                         command=self.toggle_effects, bg="#000000", fg="#00ff00",
                                         font=("Courier New", 9, "bold"), selectcolor="#000000",
                                         activebackground="#000000", activeforeground="#00ff00")
        self.btn_effects.pack(side="left", padx=5)
        
        # Speed slider
        speed_label = tk.Label(effects_ctrl, text="SPEED:", font=("Courier New", 8, "bold"),
                              fg="#ffff00", bg="#000000")
        speed_label.pack(side="left", padx=2)
        
        self.speed_label = tk.Label(effects_ctrl, text="1.0x", font=("Courier New", 8, "bold"),
                                   fg="#ff00ff", bg="#000000", width=4)
        self.speed_label.pack(side="left", padx=2)
        
        self.speed_slider = ttk.Scale(effects_ctrl, from_=0.5, to=2.0, orient="horizontal",
                                     command=self.set_effect_speed, length=100)
        self.speed_slider.set(1.0)
        self.speed_slider.pack(side="left", padx=2)
        
        # Network selector for hydrophone audio - NEON STYLED
        hydro_frame = tk.Frame(ctrl, bg="#0a0e27")
        hydro_frame.pack(side="left", padx=(20, 5), pady=5)
        
        hydro_label = tk.Label(hydro_frame, text="🎧 HYDROPHONE: ", font=("Courier New", 9, "bold"),
                              fg="#00ff88", bg="#0a0e27")
        hydro_label.pack(side="left", padx=2)
        
        self.network_select = ttk.Combobox(hydro_frame, state="readonly", width=20)
        self.network_select.pack(side="left", padx=2)
        self.network_select.bind("<<ComboboxSelected>>", self.on_network_selected)
        
        self.audio_status = tk.Label(hydro_frame, text="[SILENT]", font=("Courier New", 9, "bold"),
                                    fg="#00ff00", bg="#0a0e27", width=10)
        self.audio_status.pack(side="left", padx=10)
        
        # Status - NEON STYLED
        status = tk.Frame(self.root, bg="#0f1620", relief="raised", bd=2)
        status.pack(fill="x", padx=3, pady=3)
        
        status_title = tk.Label(status, text="║ ⚙ NEXUS STATUS TERMINAL ║", 
                               font=("Courier New", 9, "bold"), 
                               fg="#ff00ff", bg="#0f1620", pady=5)
        status_title.pack(anchor="w", padx=5)
        
        self.status_label = tk.Label(status, text="[READY] Awaiting command...", 
                                     font=("Courier New", 10, "bold"), 
                                     fg="#00ff88", bg="#0f1620", padx=10)
        self.status_label.pack(anchor="w")
        self.stats_label = tk.Label(status, text="NETWORKS: 0 | SCANS: 0", 
                                    font=("Courier New", 9), 
                                    fg="#00ffff", bg="#0f1620", padx=10, pady=5)
        self.stats_label.pack(anchor="w")
        
        # BIND KEYBOARD SHORTCUTS
        self.root.bind("<F1>", self.on_key_press)
        self.root.bind("<F2>", self.on_key_press)
        self.root.bind("<F3>", self.on_key_press)
        self.root.bind("<F4>", self.on_key_press)
        self.root.bind("<F5>", self.on_key_press)
        self.root.bind("<F6>", self.on_key_press)
        self.root.bind("<space>", self.on_key_press)
        self.root.bind("e", self.on_key_press)
        self.root.bind("r", self.on_key_press)
        self.root.bind("s", self.on_key_press)
        
        # LOG STARTUP EVENTS
        self.log_event("SYSTEM", "WiFi Scanner NEXUS initialized")
        self.log_event("INFO", "Press F1-F6 to change profiles")
        self.log_event("INFO", "Press SPACEBAR to start/stop scan")
        self.log_event("READY", "Awaiting scan command...")
        self.root.after(100, self.update_event_log_display)  # Display startup events
        
        # Start update loop
        self.packet_count = 0
        self.schedule_update()
    
    def scan_wifi_netsh(self):
        """Use Windows netsh to scan WiFi networks"""
        try:
            # Hide console window when running netsh on Windows
            import os
            creationflags = 0x08000000 if os.name == 'nt' else 0  # CREATE_NO_WINDOW
            
            result = subprocess.run(['netsh', 'wlan', 'show', 'networks', 'mode=Bssid'], 
                                  capture_output=True, text=True, timeout=10,
                                  creationflags=creationflags)
            if result.stdout:  # Only parse if we got data
                self.last_netsh_output = result.stdout  # Store for debugging
                self.parse_netsh_output(result.stdout)
                self.packet_count += 1
        except Exception as e:
            print(f"Netsh error: {e}")
    
    def set_wave_intensity(self, value):
        """Update wave intensity from slider"""
        if not self.is_muted:
            self.wave_intensity = float(value) / 100.0
        self.wave_label.config(text=f"{int(float(value))}%")
    
    def toggle_mute(self):
        """Toggle audio mute"""
        self.is_muted = not self.is_muted
        if self.is_muted:
            self.wave_intensity = 0.0
            self.btn_mute.config(bg="#ffff00", text="🔇 MUTED")
            self.audio_playing = False
        else:
            current_val = self.wave_slider.get()
            self.wave_intensity = float(current_val) / 100.0
            self.btn_mute.config(bg="#ff6600", text="🔊 MUTE")
    
    def toggle_effects(self):
        """Toggle all cyberpunk effects on/off"""
        self.effects_enabled = self.effects_var.get()
        if self.effects_enabled:
            self.btn_effects.config(fg="#00ff00")
        else:
            self.btn_effects.config(fg="#666666")
    
    def set_effect_speed(self, value):
        """Update animation speed multiplier"""
        self.effects_speed = float(value)
        self.speed_label.config(text=f"{self.effects_speed:.1f}x")
    
    def log_event(self, event_type, message):
        """Log an event for the cyberdeck event log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.event_log.append((timestamp, event_type, message))
        
        # Keep only last 100 events
        if len(self.event_log) > self.max_log_events:
            self.event_log.pop(0)
        
        # Update event log display
        if hasattr(self, 'event_display'):
            self.update_event_log_display()
    
    def update_event_log_display(self):
        """Update the event log text widget (optimized - only updates when events change)"""
        if not hasattr(self, 'event_display'):
            return
        
        try:
            # Only update if event log size has changed
            if len(self.event_log) == self.last_event_log_count:
                return
            
            self.last_event_log_count = len(self.event_log)
            
            # Save scroll position
            scroll_pos = self.event_display.yview()
            
            self.event_display.config(state="normal")
            self.event_display.delete("1.0", tk.END)
            
            # Show all events (or last 50 if too many)
            events_to_show = self.event_log[-50:] if len(self.event_log) > 50 else self.event_log
            
            for timestamp, event_type, message in events_to_show:
                # Map event type to color tag
                color_tag = "info"
                if event_type == "THREAT":
                    color_tag = "critical"
                elif event_type == "WARNING":
                    color_tag = "warning"
                elif event_type == "CRITICAL":
                    color_tag = "critical"
                elif event_type in ("SCAN", "PROFILE", "SYSTEM"):
                    color_tag = "header"
                elif event_type == "READY":
                    color_tag = "info"
                else:
                    color_tag = "info"
                
                line = f"[{timestamp}] {event_type:10} > {message}\n"
                self.event_display.insert(tk.END, line, color_tag)
            
            # Scroll to bottom to see latest events
            self.event_display.see(tk.END)
            self.event_display.config(state="disabled")
        except Exception as e:
            pass
    
    def on_key_press(self, event):
        """Handle keyboard shortcuts"""
        key = event.keysym
        
        # Profile switching: F1-F6
        profile_map = {
            "F1": "neon_green",
            "F2": "neon_cyan",
            "F3": "neon_purple",
            "F4": "neon_red",
            "F5": "neon_pink",
            "F6": "sleek_pro"
        }
        
        if key in profile_map:
            self.apply_profile_button(profile_map[key])
            self.log_event("PROFILE", f"Switched to {profile_map[key]}")
        
        # Spacebar: Start/Stop scan
        elif key == "space":
            if self.is_scanning:
                self.stop_scan()
            else:
                self.start_scan()
        
        # E: Export
        elif key == "e":
            self.export_csv()
        
        # R: Reset
        elif key == "r":
            self.clear_data()
        
        # S: Statistics (already visible, but toggle if needed)
        elif key == "s":
            self.log_event("INFO", "Statistics view active")
    
    def apply_profile_button(self, profile_name):
        """Handle profile button clicks - update button state and apply profile"""
        self.profile_var.set(profile_name)
        self.current_profile = profile_name
        
        # Update button highlighting
        for pid, btn in self.profile_buttons.items():
            if pid == profile_name:
                btn.config(relief="sunken", bd=3)
            else:
                btn.config(relief="raised", bd=2)
        
        # Apply the profile
        self.apply_ui_profile()
    
    def apply_ui_profile(self, event=None):
        """Apply a full UI color profile to entire application"""
        if not hasattr(self, 'current_profile'):
            return
        
        profile_name = self.current_profile
        theme = self.ui_themes[profile_name]
        
        # Apply to main window and major frames
        self.root.config(bg=theme["bg_main"])
        
        # Update control panel backgrounds
        for child in self.root.winfo_children():
            if isinstance(child, tk.Frame):
                if "ctrl" in str(child) or "Frame" in str(type(child)):
                    child.config(bg=theme["bg_main"])
        
        # Update radar canvas
        self.radar_canvas.config(bg=theme["radar_bg"])
        
        # Update matrix canvas
        self.matrix_canvas.config(bg=theme["bg_main"])
        
        # Update all buttons
        buttons = [
            (self.btn_start, theme["button_primary"], "#000000"),
            (self.btn_stop, theme["button_accent"], "#000000"),
            (self.btn_export, theme["button_secondary"], "#000000"),
            (self.btn_reset, theme["button_accent"], "#000000"),
            (self.btn_debug, theme["button_accent"], "#000000"),
            (self.btn_security, theme["button_secondary"], "#000000"),
            (self.btn_mute, theme["button_secondary"], "#000000")
        ]
        
        for btn, bg, fg in buttons:
            try:
                btn.config(bg=bg, fg=fg)
            except:
                pass
        
        # Update labels
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Label):
                try:
                    widget.config(bg=theme["bg_main"], fg=theme["text_primary"])
                except:
                    pass
        
        # Update stats display colors
        try:
            self.stats_display.config(bg=theme["bg_panel"], fg=theme["text_primary"])
            self.stats_display.tag_config("header", foreground=theme["text_secondary"])
            self.stats_display.tag_config("subheader", foreground=theme["text_accent"])
            self.stats_display.tag_config("secure", foreground=theme["text_primary"])
            self.stats_display.tag_config("warning", foreground=theme["button_accent"])
            self.stats_display.tag_config("critical", foreground=theme["button_secondary"])
            self.stats_display.tag_config("info", foreground=theme["text_secondary"])
        except:
            pass
        
        # Update status panel
        try:
            status_frames = [w for w in self.root.winfo_children() if isinstance(w, tk.Frame)]
            for frame in status_frames:
                frame.config(bg=theme["bg_main"])
                for child in frame.winfo_children():
                    if isinstance(child, tk.Label):
                        child.config(bg=theme["bg_main"], fg=theme["text_primary"])
                    elif isinstance(child, tk.Text):
                        child.config(bg=theme["bg_panel"], fg=theme["text_primary"])
        except:
            pass
    
    def set_radar_color_mode(self, event=None):
        """Change radar color filter/theme (legacy - kept for compatibility)"""
        # This is now handled by apply_ui_profile
        pass
    
    def on_zoom_change(self, value):
        """Handle radar zoom changes"""
        self.radar_zoom = float(value)
        self.zoom_label.config(text=f"{self.radar_zoom:.1f}x")
    
    def on_radar_drag(self, event):
        """Handle radar panning via drag"""
        if self.radar_drag_start is None:
            return
        
        start_x, start_y = self.radar_drag_start
        delta_x = event.x - start_x
        delta_y = event.y - start_y
        
        # Update pan offsets
        self.radar_pan_x += delta_x
        self.radar_pan_y += delta_y
        
        # Update drag start for next movement
        self.radar_drag_start = (event.x, event.y)
    
    def on_radar_release(self, event):
        """Stop panning when mouse is released"""
        self.radar_drag_start = None
    
    def on_radar_scroll(self, event):
        """Handle mouse wheel zoom on radar"""
        # Determine scroll direction
        if event.num == 5 or event.delta < 0:
            # Scroll down - zoom out
            new_zoom = self.radar_zoom * 0.9
        else:
            # Scroll up - zoom in
            new_zoom = self.radar_zoom * 1.1
        
        # Clamp zoom to valid range
        new_zoom = max(0.5, min(3.0, new_zoom))
        self.radar_zoom = new_zoom
        self.zoom_slider.set(new_zoom)
        self.zoom_label.config(text=f"{self.radar_zoom:.1f}x")
    
    def toggle_heatmap(self):
        """Toggle heatmap visualization on/off"""
        self.show_heatmap = not self.show_heatmap
        if self.show_heatmap:
            self.btn_heatmap.config(bg="#ff0000", text="🔥 HEATMAP ON")
            # Update network selector
            options = ["ALL NETWORKS"] + [data.get('ssid', bssid)[:30] for bssid, data in self.networks.items()]
            self.heatmap_network_select['values'] = options
            if options:
                self.heatmap_network_select.current(0)
                self.heatmap_selected_network = None  # None = all networks
        else:
            self.btn_heatmap.config(bg="#ff6600", text="🔥 HEATMAP")
            self.heatmap_network_select['values'] = []
    
    def on_heatmap_network_select(self, event=None):
        """Handle heatmap network selection"""
        selected = self.heatmap_network_select.get()
        if selected == "ALL NETWORKS":
            self.heatmap_selected_network = None
        else:
            # Find matching network BSSID
            for bssid, data in self.networks.items():
                if data.get('ssid', bssid) == selected:
                    self.heatmap_selected_network = bssid
                    break
    
    def get_signal_color(self, signal_strength):
        """Convert signal strength (0-100) to heat color gradient
        Blue (weak) → Cyan → Green → Yellow → Red (strong)
        """
        # Clamp to 0-100
        strength = max(0, min(100, signal_strength))
        
        # Create smooth color gradient
        if strength < 25:
            # Blue to Cyan (0-25)
            ratio = strength / 25
            r = 0
            g = int(255 * ratio)
            b = 255
        elif strength < 50:
            # Cyan to Green (25-50)
            ratio = (strength - 25) / 25
            r = 0
            g = 255
            b = int(255 * (1 - ratio))
        elif strength < 75:
            # Green to Yellow (50-75)
            ratio = (strength - 50) / 25
            r = int(255 * ratio)
            g = 255
            b = 0
        else:
            # Yellow to Red (75-100)
            ratio = (strength - 75) / 25
            r = 255
            g = int(255 * (1 - ratio))
            b = 0
        
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def get_radar_colors(self):
        """Get radar color scheme based on current profile"""
        theme = self.ui_themes[self.current_profile]
        return {
            "primary": theme["text_primary"],
            "secondary": theme["text_secondary"],
            "accent": theme["text_accent"],
            "grid": theme["grid_color"],
            "grid_light": theme["text_secondary"],
            "grid_diagonal": theme["bg_panel"]
        }
    
    def parse_netsh_output(self, output):
        """Parse netsh output to extract WiFi networks - tracks each BSSID separately"""
        lines = output.split('\n')
        current_ssid = None
        current_bssid = None
        current_channel = 0
        current_security = "Unknown"
        
        for line in lines:
            line_strip = line.strip()
            
            # SSID line detection
            if line_strip.startswith('SSID'):
                # Pattern: "SSID 1 : NetworkName"
                parts = line.split(':', 1)
                if len(parts) > 1:
                    ssid = parts[1].strip()
                    # Clean up the SSID
                    ssid = ssid.split('\t')[0].split('\r')[0].strip()
                    # Store SSID (even if empty)
                    current_ssid = ssid
            
            # BSSID line (MAC address) - this is the unique identifier for each access point
            if 'BSSID' in line and ':' in line:
                # Look for MAC address pattern
                match = re.search(r'([0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2})', line)
                if match:
                    current_bssid = match.group(1)
            
            # Channel parsing
            if 'Channel' in line and ':' in line:
                match = re.search(r':\s*(\d+)', line)
                if match:
                    try:
                        current_channel = int(match.group(1))
                    except:
                        pass
            
            # Authentication / Security
            if 'Authentication' in line and ':' in line:
                parts = line.split(':', 1)
                if len(parts) > 1:
                    auth = parts[1].strip()
                    if auth:
                        current_security = auth
            
            # Signal strength - this is where we save the network
            if 'Signal' in line and '%' in line:
                try:
                    match = re.search(r'(\d+)\s*%', line)
                    if match and current_bssid:
                        signal = int(match.group(1))
                        
                        # Use BSSID as unique key (each access point is separate)
                        key = current_bssid
                        
                        # Create display name: if SSID is blank, use BSSID, otherwise use SSID
                        display_name = current_ssid if (current_ssid and current_ssid.strip()) else f"Hidden_{current_bssid}"
                        
                        if key not in self.networks:
                            network_type = self.detect_network_type(display_name, current_bssid)
                            distance_text, distance_num = self.estimate_distance(signal)
                            self.networks[key] = {
                                'signal': signal, 
                                'channel': current_channel,
                                'bssid': current_bssid,
                                'ssid': display_name,  # Store display name
                                'security': current_security,
                                'type': network_type,
                                'distance': distance_text,
                                'distance_num': distance_num,
                                'frequency_band': self.get_frequency_band(current_channel)
                            }
                            
                            # Log network detection
                            security_text = current_security if current_security and current_security.strip() else "OPEN"
                            if "Open" in security_text or "WEP" in security_text:
                                self.log_event("THREAT", f"VULNERABLE network found: {display_name[:25]} ({security_text})")
                            else:
                                self.log_event("SCAN", f"Network found: {display_name[:25]} ({signal}%)")
                        else:
                            # Update if we have a stronger signal
                            if signal > self.networks[key]['signal']:
                                self.networks[key]['signal'] = signal
                                distance_text, distance_num = self.estimate_distance(signal)
                                self.networks[key]['distance'] = distance_text
                                self.networks[key]['distance_num'] = distance_num
                            if current_channel > 0:
                                self.networks[key]['channel'] = current_channel
                except:
                    pass
    
    def detect_network_type(self, ssid, bssid=None):
        """Detect network type from SSID and/or BSSID (MAC address)"""
        ssid_lower = ssid.lower()
        
        # Router brands
        if any(x in ssid_lower for x in ['netgear', 'tp-link', 'linksys', 'asus', 'dlink', 'router', 'wifi', 'network', 'ee']):
            return "🖥️ ROUTER"
        
        # iPhones/iPads
        if any(x in ssid_lower for x in ['iphone', 'ipad', "iphone's"]):
            return "🍎 iPhone/iPad"
        
        # Android phones
        if any(x in ssid_lower for x in ['galaxy', 'pixel', 'motorola', 'oneplus', 'moto', 'android', 'samsung', 'huawei', 'xiaomi', 'oppo', 'vivo']):
            return "📱 Android Phone"
        
        # Generic mobile/hotspot
        if any(x in ssid_lower for x in ['hotspot', 'mobile', 'phone', 'cellular', 'data']):
            return "📱 Mobile Device"
        
        # Tablets
        if any(x in ssid_lower for x in ['tablet', 'ipad', 'nexus']):
            return "📑 Tablet"
        
        # Smart home / IoT devices
        if any(x in ssid_lower for x in ['alexa', 'echo', 'nest', 'smart', 'iot', 'home', 'bulb', 'light', 'plug', 'lock', 'thermostat']):
            return "🏠 Smart Home"
        
        # Cameras
        if any(x in ssid_lower for x in ['camera', 'cam', 'cctv', 'wyze', 'ring']):
            return "📷 Camera"
        
        # Smart TV / Media
        if any(x in ssid_lower for x in ['tv', 'roku', 'chromecast', 'appletv', 'firestick', 'kodi', 'plex', 'media']):
            return "📺 Media Device"
        
        # Gaming
        if any(x in ssid_lower for x in ['playstation', 'xbox', 'nintendo', 'ps4', 'ps5', 'switch', 'gaming']):
            return "🎮 Gaming Console"
        
        # Printers
        if any(x in ssid_lower for x in ['print', 'printer', 'hp', 'epson', 'brother', 'canon']):
            return "🖨️ Printer"
        
        # Radios / WiFi Calling
        if any(x in ssid_lower for x in ['radio', 'walkie', 'cb', 'ham', 'amateur', 'dmr']):
            return "📻 Radio Device"
        
        # Guest networks
        if any(x in ssid_lower for x in ['guest', 'public', 'visitor', 'temp']):
            return "🌐 GUEST"
        
        # Enterprise/Office
        if any(x in ssid_lower for x in ['office', 'corp', 'enterprise', 'business', 'work', 'company']):
            return "🏢 OFFICE"
        
        # Cafe/Business
        if any(x in ssid_lower for x in ['cafe', 'starbucks', 'mcdonalds', 'airport', 'hotel', 'restaurant', 'bar', 'pub']):
            return "🏪 PUBLIC"
        
        # Detect by BSSID manufacturer - check MAC address as fallback for hidden/unknown networks
        if bssid:
            mac_detection = self.detect_by_mac(bssid)
            # If MAC detection found something other than UNKNOWN, use it
            if mac_detection != "❓ UNKNOWN":
                return mac_detection
        
        # Default for unrecognized
        return "📶 PRIVATE"
    
    def detect_by_mac(self, bssid):
        """Detect device type by MAC address manufacturer prefix"""
        if not bssid:
            return "📶 PRIVATE"
        
        # Extract first 3 octets (manufacturer ID)
        mac_prefix = bssid[:8].upper()
        
        # Apple prefixes (iPhones, iPads, Macs)
        apple_prefixes = ['00:1A:92', '00:1D:4F', '00:3D:44', '00:50:F2', '00:67:EB', '00:84:F3', '00:AA:00', '00:CB:00', '00:E0:4C', '00:E0:CF', '00:E0:D6', '00:E0:F0', '00:E0:FE', '00:E0:FF', '00:FC:6B', '00:FE:AA', '00:FE:FF', '02:00:4C', '02:1A:11', '02:5A:14', '02:84:B1', '02:BD:18', '02:C1:D2', '02:E0:4C', '02:E0:CF', '02:E0:D6', '02:E0:F0', '02:E0:FE', '02:E0:FF', '02:FC:6B', '02:FE:AA', '02:FE:FF', '06:03:7F', '06:1A:11', '06:5A:14', '06:84:B1', '06:BD:18', '06:C1:D2', '0A:00:4C', '0A:1A:11', '0A:5A:14', '0A:84:B1', '0A:BD:18', '0A:C1:D2', '0A:E0:4C', '0A:E0:CF', '0A:E0:D6', '0A:E0:F0', '0A:E0:FE', '0A:E0:FF', '0A:FC:6B', '0A:FE:AA', '0A:FE:FF', '0C:74:C2', '14:10:9F', '14:20:4F', '14:4D:E8', '14:7D:DA', '14:CC:20', '18:8B:45', '18:AF:61', '1C:52:16', '1C:AB:2D', '1E:74:9D', '24:A8:84', '28:6F:1F', '2C:1F:23', '2C:54:91', '30:AE:F3', '34:AB:95', '38:BC:1A', '38:C0:EB', '3C:37:86', '40:16:3E', '40:CB:C0', '44:2A:60', '44:48:C1', '48:5A:3F', '4C:0B:BE', '4C:51:99', '50:3A:ED', '50:92:B9', '54:04:A6', '54:13:79', '54:6C:0E', '54:AB:3A', '58:1F:AA', '58:B0:35', '5C:51:4F', '5C:96:9D', '60:82:69', '64:4B:F0', '68:64:4B', '6C:40:08', '70:48:0F', '70:EA:CA', '74:E1:B6', '78:4F:43', '78:9F:70', '7C:D1:C3', '80:D6:B7', '80:E6:50', '84:38:35', '84:38:38', '88:63:DF', '8C:2E:8B', '8C:7C:92', '90:27:E4', '94:E9:79', '98:01:A7', 'A4:5E:60', 'A8:66:7F', 'A8:BB:CF', 'AC:1F:74', 'B0:34:95', 'B4:0B:44', 'B4:6B:FC', 'B4:D5:BD', 'B8:09:8A', 'B8:FF:FE', 'BC:09:CF', 'C0:3C:59', 'C8:69:CD', 'CC:07:AB', 'D0:03:4B', 'D0:11:22', 'D0:23:BE', 'D0:5F:B8', 'D4:6E:0E', 'D4:97:0B', 'D8:30:62', 'D8:96:95', 'DC:2B:61', 'DC:52:84', 'DC:6C:DB', 'E0:AC:CB', 'E0:D5:5C', 'E4:1A:EC', 'E4:5F:01', 'E8:8D:28', 'EC:22:80', 'F0:D1:A9', 'F4:F1:5A', 'F8:FF:C2', 'FC:25:8F', 'FC:F5:C4']
        
        # Samsung prefixes (phones, tablets)
        samsung_prefixes = ['00:07:AB', '00:0F:B5', '00:11:D9', '00:1A:EF', '00:1E:73', '00:21:5C', '00:37:B7', '10:68:FF', '14:48:97', '1C:99:E1', '24:5E:BE', '2C:26:D7', '30:5A:3A', '38:AA:3C', '50:65:F3', '54:27:1E', '58:17:0C', '5C:51:88', '64:32:29', '70:5A:0F', '78:47:1D', '7C:1C:05', '80:35:C1', '8C:2E:8B', '94:65:2D', '98:52:3D', 'A0:4C:E5', 'A4:45:D2', 'A8:5B:78', 'B0:72:BF', 'B4:79:A7', 'BC:85:56', 'C0:F2:FB', 'CC:64:8B', 'D4:12:35', 'D8:FD:B8', 'E0:55:3F', 'E4:02:9F', 'E8:03:9A', 'EC:1A:59', 'F0:72:EA', 'F4:6D:04', 'F8:A9:D0', 'FC:A8:9A']
        
        # TP-Link prefixes (routers, access points)
        tp_link_prefixes = ['00:0C:29', '00:1D:7E', '00:25:86', '00:50:43', '34:25:C6', '38:84:2E', '40:4E:F2', '48:02:2A', '50:78:B3', '58:3F:99', '64:66:B6', '68:FD:CA', '70:4F:57', '74:27:EA', '78:0F:77', '80:82:39', '84:18:88', '8C:AA:6D', '90:4C:E5', '94:87:E0', '98:DA:C4', 'A0:0B:BA', 'A4:12:69', 'A8:5E:60', 'AC:BC:32', 'B0:95:75', 'B4:6B:FC', 'B8:78:2E', 'BC:14:85', 'C0:83:08']
        
        # Google / Nest prefixes
        google_prefixes = ['00:18:6A', '08:ED:B7', '14:2D:27', '34:08:04', '40:16:3E', '54:60:09', '5A:0A:95', '78:7B:8A', '80:A5:89', '84:1B:5E', '90:48:9A', '98:5A:EB', 'AA:BB:CC', 'BC:AE:C5', 'CC:29:F5', 'F0:9F:C2']
        
        # Xiaomi prefixes (phones, IoT)
        xiaomi_prefixes = ['2C:AB:8B', '34:CE:00', '54:EF:14', '78:11:DC', '7C:DD:90', '8A:5B:E8', 'A4:B1:95', 'BC:CB:43', 'C0:C1:C0', 'E0:9D:31', '00:13:3F', '48:0F:CF', '54:27:1E', 'F0:76:1C']
        
        # Amazon / Fire prefixes
        amazon_prefixes = ['00:0A:95', '4C:EF:B8', 'F0:27:2D', 'F4:26:81']
        
        # Roku prefixes (media devices)
        roku_prefixes = ['78:4A:C5', '84:0F:AD', '88:72:39', 'AC:80:0F', 'B0:EE:7B', 'D0:33:11', 'F0:6B:EE']
        
        # Nintendo prefixes (gaming)
        nintendo_prefixes = ['00:09:BF', '00:12:44', '00:17:AB', '00:1F:32', '00:23:CC', '14:10:9F', '18:2A:7B', '34:AF:86', '68:A8:6D', '78:A2:A0', 'A4:EF:37', 'A8:BB:CF', 'B8:3E:0C', 'DC:68:EB', 'E0:2B:D9', 'F6:2B:D9']
        
        # Sony / PlayStation prefixes
        sony_prefixes = ['00:04:9F', '00:0C:3C', '00:13:87', '00:15:AF', '00:1B:FB', '00:20:E6', '00:26:6C', '00:50:F2', '2C:F0:EE', '70:28:8B', '8C:56:00', 'A0:1D:48', 'A4:5E:60', 'B0:D0:9C']
        
        # HP prefixes (printers)
        hp_prefixes = ['00:14:38', '00:1B:24', '00:1D:7E', '00:1E:0B', '00:25:86', '00:50:F2', '34:64:A9', '50:E5:49', '58:97:BD', '80:CF:5D', 'C0:18:85', 'D4:6E:0E', 'F4:CE:46']
        
        # Amazon Alexa / Echo
        alexa_prefixes = ['00:0A:95', '4C:EF:B8', 'AC:63:BE', 'FC:77:74']
        
        # Motorola / Lenovo phone prefixes
        motorola_prefixes = ['00:13:10', '00:1D:72', '00:21:86', '00:24:D7', '00:1A:8A', '34:00:A3', '78:47:1D', 'A4:67:06', '00:0E:6E', 'A8:5E:60']
        
        # LG phone prefixes
        lg_prefixes = ['00:07:E9', '00:13:E0', '00:1A:D7', '00:1E:7D', '00:22:0D', '44:F4:6D', 'F8:27:EA', 'AC:3A:7A']
        
        # HTC/OnePlus prefixes
        htc_oneplus_prefixes = ['00:0F:D5', '00:18:6E', '00:1F:3A', '00:25:4B', '0C:E4:41', '34:23:BA', '70:F9:6D', 'B8:F6:55']
        
        # Generic mobile detection by common patterns
        generic_mobile = ['00:13:10', '00:1A:89', '1C:9C:C8', '54:35:FE']
        
        # Check prefixes in order
        if mac_prefix in apple_prefixes:
            return "🍎 iPhone/iPad"
        elif mac_prefix in samsung_prefixes:
            return "📱 Samsung Phone"
        elif mac_prefix in motorola_prefixes:
            return "📱 Motorola Phone"
        elif mac_prefix in lg_prefixes:
            return "📱 LG Phone"
        elif mac_prefix in htc_oneplus_prefixes:
            return "📱 OnePlus Phone"
        elif mac_prefix in xiaomi_prefixes:
            return "📱 Xiaomi Phone"
        elif mac_prefix in google_prefixes:
            return "🔵 Google Device"
        elif mac_prefix in amazon_prefixes:
            return "📦 Amazon Device"
        elif mac_prefix in roku_prefixes:
            return "📺 Roku Media"
        elif mac_prefix in nintendo_prefixes:
            return "🎮 Nintendo Console"
        elif mac_prefix in sony_prefixes:
            return "🎮 PlayStation"
        elif mac_prefix in hp_prefixes:
            return "🖨️ HP Printer"
        elif mac_prefix in tp_link_prefixes:
            return "🖥️ TP-Link Router"
        elif mac_prefix in alexa_prefixes:
            return "🏠 Amazon Alexa"
        elif mac_prefix in generic_mobile:
            return "📱 Mobile Device"
        
        # Generic detection by pattern - if MAC starts with common mobile vendor prefixes
        if bssid.startswith(('00:', '02:', '06:', '0A:', '0E:', '12:', '16:', '1A:', '1E:', 'A0:', 'A4:', 'A8:', 'AC:', 'B0:', 'B4:', 'B8:', 'BC:')):
            # These are randomized/private MAC prefixes often used by mobile devices
            # But exclude obvious routers
            if not bssid.startswith(('00:0C:29', '00:50:F2', '00:1D:7E', '34:64:A9')):  # Exclude known routers
                # Only flag as mobile if signal strength would support it (not every device)
                return "📱 Mobile Device"
        
        return "❓ UNKNOWN"
    
    def estimate_distance(self, signal_strength):
        """Estimate distance from signal strength (RSSI to distance)
        Returns both text and numeric value for sorting
        Extended range: can detect weak signals up to 500ft+"""
        if signal_strength >= 90:
            return "~5ft", 5
        elif signal_strength >= 80:
            return "~15ft", 15
        elif signal_strength >= 70:
            return "~30ft", 30
        elif signal_strength >= 60:
            return "~60ft", 60
        elif signal_strength >= 50:
            return "~100ft", 100
        elif signal_strength >= 40:
            return "~150ft", 150
        elif signal_strength >= 30:
            return "~250ft", 250
        elif signal_strength >= 20:
            return "~350ft", 350
        else:
            return "~500ft+", 500
    
    def get_frequency_band(self, channel):
        """Determine frequency band from WiFi channel"""
        if 1 <= channel <= 13:
            return "2.4 GHz"
        elif 14 <= channel <= 165:
            return "5 GHz"
        else:
            return "Unknown"
    
    def analyze_encryption_security(self, auth_string):
        """Analyze encryption type and return risk level with details
        Returns: (risk_level, color, details, vulnerabilities)
        risk_level: CRITICAL, HIGH, MEDIUM, LOW, SECURE
        """
        auth_lower = auth_string.lower()
        
        # CRITICAL VULNERABILITIES - Open/No Auth
        if 'open' in auth_lower or 'none' in auth_lower or not auth_string:
            return ("🔴 CRITICAL", "#ff0000", "No Authentication", 
                   ["No encryption", "Anyone can connect", "All traffic in plaintext", 
                    "Easy network hijacking", "Easy man-in-the-middle attacks"])
        
        # WEP - Deprecated and broken
        if 'wep' in auth_lower:
            return ("🔴 CRITICAL", "#ff0000", "WEP (Broken)", 
                   ["WEP is completely broken", "Can be cracked in minutes", 
                    "Deprecated since 2003", "Weak key scheduling", 
                    "Vulnerable to IV collision attacks"])
        
        # WPA Personal (decent, but depends on password strength)
        if 'wpa-personal' in auth_lower or 'wpa' in auth_lower and 'personal' in auth_lower:
            return ("🟡 MEDIUM", "#ffff00", "WPA-Personal", 
                   ["Vulnerable to brute force attacks", "Password strength matters", 
                    "Susceptible to dictionary attacks", "Should use 32+ char password"])
        
        # WPA2 Personal - Good standard
        if 'wpa2-personal' in auth_lower or ('wpa2' in auth_lower and 'personal' in auth_lower):
            return ("🟢 GOOD", "#00ff00", "WPA2-Personal", 
                   ["Strong encryption (AES-CCMP)", "Secure if good password", 
                    "Industry standard for home networks"])
        
        # WPA3 - Latest, most secure
        if 'wpa3' in auth_lower:
            return ("🟢 SECURE", "#00ff00", "WPA3 (Latest)", 
                   ["Latest WiFi security standard", "Simultaneous Authentication of Equals (SAE)", 
                    "Protection against brute-force attacks", "Strong against password cracking"])
        
        # WPA2-Enterprise - Certificate based
        if 'wpa2-enterprise' in auth_lower or ('wpa2' in auth_lower and 'enterprise' in auth_lower):
            return ("🟢 SECURE", "#00ff00", "WPA2-Enterprise (EAP)", 
                   ["Certificate-based authentication", "Highest security for enterprise", 
                    "No shared password", "802.1X authentication"])
        
        # WPA3-Enterprise  
        if 'wpa3-enterprise' in auth_lower:
            return ("🟢 SECURE", "#00ff00", "WPA3-Enterprise (EAP)", 
                   ["Latest enterprise security", "Certificate-based", 
                    "Highest security level available"])
        
        # Default/unknown
        return ("🟡 UNKNOWN", "#ff9900", auth_string, 
               ["Security type unclear", "Verify network details"])
    
    def detect_rogue_networks(self):
        """Detect potential rogue/duplicate networks
        Returns list of suspicious networks"""
        suspicious = []
        ssid_groups = defaultdict(list)
        
        # Group networks by SSID
        for bssid, data in self.networks.items():
            ssid = data.get('ssid', bssid)
            ssid_groups[ssid].append(bssid)
        
        # Find duplicate SSIDs (potential rogue networks)
        for ssid, bssids in ssid_groups.items():
            if len(bssids) > 1:
                # Sort by signal strength
                sorted_bssids = sorted(bssids, 
                    key=lambda b: self.networks[b]['signal'], reverse=True)
                
                # Check for suspicious patterns
                for i, bssid in enumerate(sorted_bssids):
                    data = self.networks[bssid]
                    
                    # Flag weaker network with same SSID as potential rogue
                    if i > 0:
                        stronger = self.networks[sorted_bssids[0]]
                        signal_diff = stronger['signal'] - data['signal']
                        
                        # If signal is much weaker but still detectable, it could be a rogue
                        if 15 <= signal_diff <= 40:
                            suspicious.append({
                                'ssid': ssid,
                                'bssid': bssid,
                                'type': 'WEAK_DUPLICATE',
                                'signal': data['signal'],
                                'description': f"Duplicate SSID with weaker signal ({signal_diff}dB lower)"
                            })
        
        return suspicious
    
    def generate_security_report(self):
        """Generate comprehensive security audit report"""
        self.security_text.config(state="normal")
        self.security_text.delete("1.0", "end")
        
        if not self.networks:
            self.security_text.insert("end", "⏳ Scanning for networks...\nPress 'INITIATE' to start scan.", "status")
            self.security_text.config(state="disabled")
            return
        
        report = f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    🛡️  WIRELESS SECURITY AUDIT REPORT 🛡️                     ║
║                         Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
╚═══════════════════════════════════════════════════════════════════════════════╝

📊 SCAN SUMMARY
───────────────────────────────────────────────────────────────────────────────
  Total Networks Detected: {len(self.networks)}
  Scans Completed: {self.packet_count}
  Scan Time: {datetime.now().strftime('%H:%M:%S')}


🔴 CRITICAL VULNERABILITIES
───────────────────────────────────────────────────────────────────────────────
"""
        
        critical_count = 0
        high_count = 0
        medium_count = 0
        
        # Sort networks by signal strength
        sorted_networks = sorted(self.networks.items(), 
                                key=lambda x: x[1]['signal'], reverse=True)
        
        # Find critical vulnerabilities
        for bssid, data in sorted_networks:
            auth = data.get('security', 'Unknown')
            risk_level, color, desc, vulns = self.analyze_encryption_security(auth)
            
            if 'CRITICAL' in risk_level:
                critical_count += 1
                ssid = data.get('ssid', bssid)
                report += f"""
  ⚠️  {ssid}
      MAC Address: {bssid}
      Signal Strength: {data['signal']}%
      Channel: {data.get('channel', '?')}
      Authentication: {auth}
      
      Vulnerabilities:
"""
                for vuln in vulns:
                    report += f"        • {vuln}\n"
            elif 'HIGH' in risk_level:
                high_count += 1
            elif 'MEDIUM' in risk_level:
                medium_count += 1
        
        if critical_count == 0:
            report += "\n      ✓ No critical vulnerabilities detected\n"
        
        # Summary stats
        report += f"""

📈 RISK DISTRIBUTION
───────────────────────────────────────────────────────────────────────────────
  🔴 Critical: {critical_count} networks
  🟠 High: {high_count} networks
  🟡 Medium: {medium_count} networks
  🟢 Secure/Good: {len(self.networks) - critical_count - high_count - medium_count} networks


🔍 DETAILED NETWORK SECURITY ANALYSIS
───────────────────────────────────────────────────────────────────────────────
"""
        
        for idx, (bssid, data) in enumerate(sorted_networks, 1):
            auth = data.get('security', 'Unknown')
            risk_level, color, desc, vulns = self.analyze_encryption_security(auth)
            ssid = data.get('ssid', bssid)
            device_type = data.get('type', '?')
            
            report += f"""
{idx}. {ssid}
   ├─ Risk Level: {risk_level}
   ├─ MAC Address (BSSID): {bssid}
   ├─ Device Type: {device_type}
   ├─ Signal Strength: {data['signal']}%
   ├─ Distance: {data.get('distance', '?')}
   ├─ Frequency Band: {data.get('frequency_band', 'Unknown')}
   ├─ Channel: {data.get('channel', '?')}
   ├─ Authentication: {desc}
   └─ Channel Vulnerabilities:
"""
            for vuln in vulns:
                report += f"      • {vuln}\n"
        
        # Rogue network detection
        rogues = self.detect_rogue_networks()
        if rogues:
            report += f"""

🚨 SUSPICIOUS NETWORKS DETECTED
───────────────────────────────────────────────────────────────────────────────
   ⚠️  WARNING: Potential rogue/honeypot networks detected!
"""
            for rogue in rogues:
                report += f"""
   • {rogue['ssid']}
     MAC: {rogue['bssid']}
     Signal: {rogue['signal']}%
     Issue: {rogue['description']}
     ACTION: Avoid connecting to this network
"""
        
        # Recommendations
        report += """

💡 RECOMMENDATIONS
───────────────────────────────────────────────────────────────────────────────
   1. USE WPA2/WPA3-PERSONAL for home networks
      • Avoid WPA-Personal (too weak)
      • NEVER use WEP (completely broken)
      • NEVER connect to Open networks for sensitive data

   2. PASSWORD STRENGTH
      • Use 32+ characters for WPA/WPA2
      • Include uppercase, lowercase, numbers, special chars
      • Avoid dictionary words and common patterns
      • Change default router password

   3. ENTERPRISE NETWORKS
      • Should use WPA2/WPA3-Enterprise (EAP)
      • Certificate-based authentication
      • No shared passwords

   4. PUBLIC NETWORK USAGE
      • NEVER access sensitive accounts on public WiFi
      • Use VPN (Virtual Private Network) on public networks
      • Disable auto-connect to open networks
      • Disable file sharing on public connections

   5. ROUTER SECURITY
      • Keep router firmware updated
      • Disable WPS (WiFi Protected Setup) - easily bypassed
      • Use strong admin password
      • Disable remote management
      • Hide SSID broadcast if in isolated area
      • Enable MAC filtering if needed

   6. DEVICE SECURITY
      • Keep WiFi drivers updated
      • Use Windows Firewall
      • Install antivirus/anti-malware
      • Disable shared folders on untrusted networks


═══════════════════════════════════════════════════════════════════════════════
Report generated by NEXUS Security Audit | Use responsibly and legally only
═══════════════════════════════════════════════════════════════════════════════
"""
        
        self.security_text.insert("1.0", report)
        self.security_text.config(state="disabled")
    
    def export_security_report_html(self):
        """Export security audit report as HTML and display in SECURITY AUDIT tab"""
        if not self.networks:
            messagebox.showwarning("Export Error", "No networks to export. Run a scan first.")
            return
        
        # Generate report display in the Security Audit tab
        self.generate_security_report()
        
        # Switch to Security Audit tab to show the report
        self.notebook.select(1)  # Index 1 = Security Audit tab
        
        # Then export to HTML file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"wifi_security_report_{timestamp}.html"
        
        try:
            # Create HTML report
            html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>WiFi Security Audit Report</title>
    <style>
        body {{ font-family: 'Courier New', monospace; background: #000; color: #00ff00; margin: 20px; }}
        h1, h2 {{ color: #00ffff; border-bottom: 2px solid #ff00ff; padding: 10px; }}
        .critical {{ background: #330000; color: #ff0000; padding: 10px; margin: 10px 0; border-left: 5px solid #ff0000; }}
        .high {{ background: #333000; color: #ffaa00; padding: 10px; margin: 10px 0; border-left: 5px solid #ffaa00; }}
        .medium {{ background: #333300; color: #ffff00; padding: 10px; margin: 10px 0; border-left: 5px solid #ffff00; }}
        .good {{ background: #003300; color: #00ff00; padding: 10px; margin: 10px 0; border-left: 5px solid #00ff00; }}
        .network {{ background: #0a0e27; padding: 15px; margin: 15px 0; border: 1px solid #00ffff; }}
        table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
        th, td {{ border: 1px solid #00ff00; padding: 8px; text-align: left; }}
        th {{ background: #0f1620; color: #00ffff; }}
        tr:nth-child(even) {{ background: #0a0e27; }}
        .rogue {{ background: #330000; border: 2px solid #ff0000; padding: 15px; margin: 15px 0; }}
        .recommendation {{ background: #001a33; border-left: 5px solid #00ffff; padding: 10px; margin: 10px 0; }}
        .timestamp {{ color: #ff00ff; font-size: 0.9em; }}
    </style>
</head>
<body>
<h1>🛡️ WIRELESS NETWORK SECURITY AUDIT REPORT</h1>
<p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>

<h2>📊 SCAN SUMMARY</h2>
<table>
    <tr><th>Metric</th><th>Value</th></tr>
    <tr><td>Total Networks</td><td>{len(self.networks)}</td></tr>
    <tr><td>Scans Completed</td><td>{self.packet_count}</td></tr>
    <tr><td>Report Generated</td><td>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</td></tr>
</table>

<h2>🔍 NETWORK SECURITY STATUS</h2>
"""
            
            # Analyze networks and categorize
            critical_nets = []
            high_nets = []
            medium_nets = []
            good_nets = []
            
            for bssid, data in self.networks.items():
                auth = data.get('security', 'Unknown')
                risk_level, color, desc, vulns = self.analyze_encryption_security(auth)
                
                if 'CRITICAL' in risk_level:
                    critical_nets.append((bssid, data, risk_level, desc, vulns))
                elif 'HIGH' in risk_level:
                    high_nets.append((bssid, data, risk_level, desc, vulns))
                elif 'MEDIUM' in risk_level:
                    medium_nets.append((bssid, data, risk_level, desc, vulns))
                else:
                    good_nets.append((bssid, data, risk_level, desc, vulns))
            
            # Critical networks
            if critical_nets:
                html += "<h3>🔴 CRITICAL VULNERABILITIES</h3>"
                for bssid, data, risk, desc, vulns in critical_nets:
                    ssid = data.get('ssid', bssid)
                    html += f"""<div class="critical">
<strong>{ssid}</strong><br>
MAC: {bssid}<br>
Signal: {data['signal']}% | Channel: {data.get('channel', '?')} | {data.get('frequency_band', 'Unknown')}<br>
Auth: {desc}<br>
<strong>Vulnerabilities:</strong>
<ul>
"""
                    for vuln in vulns:
                        html += f"<li>{vuln}</li>"
                    html += "</ul></div>"
            
            # Detailed network table
            html += "<h2>📈 DETAILED NETWORK ANALYSIS</h2>"
            html += "<table><tr><th>Network</th><th>BSSID</th><th>Security</th><th>Signal</th><th>Channel</th></tr>"
            
            for bssid, data in sorted(self.networks.items(), 
                                     key=lambda x: x[1]['signal'], reverse=True):
                auth = data.get('security', 'Unknown')
                risk_level, _, desc, _ = self.analyze_encryption_security(auth)
                ssid = data.get('ssid', bssid)
                
                # Determine row class
                if 'CRITICAL' in risk_level:
                    row_class = 'critical'
                elif 'HIGH' in risk_level:
                    row_class = 'high'
                elif 'MEDIUM' in risk_level:
                    row_class = 'medium'
                else:
                    row_class = 'good'
                
                html += f"""<tr class="{row_class}">
<td>{ssid}</td>
<td>{bssid}</td>
<td>{desc}</td>
<td>{data['signal']}%</td>
<td>{data.get('channel', '?')}</td>
</tr>"""
            
            html += "</table>"
            
            # Rogue network detection
            rogues = self.detect_rogue_networks()
            if rogues:
                html += """<h2>🚨 SUSPICIOUS NETWORKS</h2>"""
                for rogue in rogues:
                    html += f"""<div class="rogue">
<strong>⚠️  POTENTIAL ROGUE NETWORK</strong><br>
SSID: {rogue['ssid']}<br>
MAC: {rogue['bssid']}<br>
Signal: {rogue['signal']}%<br>
Issue: {rogue['description']}<br>
<strong>ACTION: Avoid connecting to this network</strong>
</div>"""
            
            # Recommendations
            html += """<h2>💡 SECURITY RECOMMENDATIONS</h2>
<div class="recommendation">
<strong>1. Use WPA2/WPA3-Personal for home networks</strong><br>
• Avoid WPA-Personal (too weak)<br>
• NEVER use WEP (completely broken)<br>
• NEVER connect to Open networks for sensitive data
</div>

<div class="recommendation">
<strong>2. Strong Passwords</strong><br>
• Use 32+ characters<br>
• Include uppercase, lowercase, numbers, special characters<br>
• Avoid dictionary words<br>
• Change default router password
</div>

<div class="recommendation">
<strong>3. Public Network Safety</strong><br>
• NEVER access sensitive accounts without VPN<br>
• Disable auto-connect to open networks<br>
• Disable file sharing on public connections
</div>

<div class="recommendation">
<strong>4. Router Security</strong><br>
• Keep firmware updated<br>
• Disable WPS (WiFi Protected Setup)<br>
• Use strong admin password<br>
• Disable remote management
</div>

<div class="recommendation">
<strong>5. Device Security</strong><br>
• Keep WiFi drivers updated<br>
• Use Windows Firewall<br>
• Install antivirus software<br>
• Disable shared folders on untrusted networks
</div>
</body>
</html>"""
            
            # Write to file
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html)
            
            messagebox.showinfo("Export Successful", 
                              f"Security report exported to:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export report:\n{str(e)}")
    
    def detect_threats(self):
        """Detect new threats and track alert history"""
        current_bssids = set(self.networks.keys())
        previous_bssids = set(self.previous_networks.keys())
        
        # Find new networks
        new_networks = current_bssids - previous_bssids
        
        needs_display_update = False
        has_critical = False
        
        for bssid in new_networks:
            if bssid in self.whitelisted:
                continue  # Skip whitelisted networks
            
            data = self.networks[bssid]
            auth = data.get('security', 'Unknown')
            risk_level, color, desc, vulns = self.analyze_encryption_security(auth)
            
            # Create alert
            alert = {
                'timestamp': datetime.now(),
                'bssid': bssid,
                'ssid': data.get('ssid', bssid),
                'signal': data['signal'],
                'risk': risk_level,
                'security': desc,
                'type': 'NEW_NETWORK'
            }
            
            self.alert_history.append(alert)
            needs_display_update = True
            
            # Play alert sound - only critical for ACTUAL vulnerabilities (open networks)
            if 'No Authentication' in desc or 'WEP' in desc:
                # Run audio in separate thread so it doesn't block UI
                threading.Thread(target=lambda: self.play_threat_alert('critical'), daemon=True).start()
                self.trigger_border_flash()
                has_critical = True  # Trigger animation
            else:
                threading.Thread(target=lambda: self.play_threat_alert('info'), daemon=True).start()
        
        # Trigger alert flash animation if critical found
        if has_critical:
            self.alert_flash = 10  # Animate for 10 frames
        
        # Update threat display only if new networks detected
        if needs_display_update:
            self.update_threat_display()
        
        # Store current networks as previous for next scan
        self.previous_networks = dict(self.networks)
    
    def play_threat_alert(self, threat_level):
        """Play audio alert for threats"""
        if not winsound or self.is_muted:
            return
        
        if threat_level == 'critical':
            # CRITICAL: Fast beeping alarm
            for _ in range(4):
                winsound.Beep(2000, 150)  # High pitch, short burst
                time.sleep(0.1)
            for _ in range(2):
                winsound.Beep(1500, 150)
                time.sleep(0.1)
        
        elif threat_level == 'high':
            # HIGH: Warble pattern
            for _ in range(3):
                winsound.Beep(1800, 200)
                time.sleep(0.15)
                winsound.Beep(1200, 200)
                time.sleep(0.15)
        
        elif threat_level == 'info':
            # INFO: Single alert tone
            winsound.Beep(1500, 300)
    
    def trigger_border_flash(self):
        """Trigger red border flash effect"""
        self.border_flash = 15  # Frames to flash
    
    def update_threat_display(self):
        """Update threat monitor display with alert history"""
        self.threat_text.config(state="normal")
        self.threat_text.delete("1.0", "end")
        
        if not self.alert_history:
            header = "✓ NO NEW NETWORKS DETECTED\n"
            header += "═" * 75 + "\n"
            self.threat_text.insert("end", header, "action")
            self.threat_text.insert("end", "\nWaiting for new networks to appear...\n", "info")
            self.threat_text.config(state="disabled")
            return
        
        # Display alert header
        header = f"� ACTIVITY MONITOR - {len(self.alert_history)} NEW NETWORKS\n"
        header += "═" * 75 + "\n\n"
        self.threat_text.insert("end", header, "header")
        
        # Display alerts in reverse chronological order (newest first)
        critical_count = 0
        for alert in reversed(self.alert_history):
            if 'No Authentication' in alert['security'] or 'WEP' in alert['security']:
                critical_count += 1
            
            # Format timestamp
            ts = alert['timestamp'].strftime("%H:%M:%S")
            
            # Alert entry
            alert_text = f"⏰ {ts} "
            self.threat_text.insert("end", alert_text, "timestamp")
            
            # Risk level indicator - use appropriate tag
            risk_text = f"{alert['risk']}\n"
            if 'No Authentication' in alert['security'] or 'WEP' in alert['security']:
                self.threat_text.insert("end", risk_text, "critical")
            else:
                self.threat_text.insert("end", risk_text, "info")
            
            # Network info
            info = f"   📡 {alert['ssid']}\n"
            info += f"   🔌 MAC: {alert['bssid']}\n"
            info += f"   📊 Signal: {alert['signal']}%\n"
            info += f"   🔐 Security: {alert['security']}\n"
            self.threat_text.insert("end", info, "info")
            
            # Action buttons (visual only in text)
            action = "   [WHITELIST]  [DETAILS]\n"
            self.threat_text.insert("end", action, "action")
            self.threat_text.insert("end", "\n" + "─" * 75 + "\n\n", "header")
        
        # Summary at bottom
        summary = f"\n{'═' * 75}\n"
        summary += f"UNENCRYPTED NETWORKS: {critical_count}\n"
        summary += f"TOTAL NEW NETWORKS: {len(self.alert_history)}\n"
        summary += f"Last Updated: {datetime.now().strftime('%H:%M:%S')}\n"
        self.threat_text.insert("end", summary, "header")
        
        self.threat_text.config(state="disabled")
    
    def update_statistics_display(self):
        """Update statistics tab with network aggregation"""
        self.stats_display.config(state="normal")
        self.stats_display.delete("1.0", "end")
        
        if not self.networks:
            self.stats_display.insert("end", "⏳ Scanning for networks...\nPress 'INITIATE' to start scan.", "info")
            self.stats_display.config(state="disabled")
            return
        
        # Calculate statistics
        total_networks = len(self.networks)
        
        # Encryption breakdown
        enc_count = {"WEP": 0, "WPA": 0, "WPA2": 0, "WPA3": 0, "Open": 0, "Unknown": 0}
        signal_bands = {"Excellent (80-100%)": 0, "Good (60-79%)": 0, "Fair (40-59%)": 0, "Weak (20-39%)": 0, "Poor (<20%)": 0}
        frequency_bands = {"2.4GHz": 0, "5GHz": 0, "6GHz": 0, "Unknown": 0}
        risk_levels = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "SECURE": 0}
        device_types = {}
        
        for bssid, data in self.networks.items():
            # Skip hidden devices
            if bssid in self.hidden_devices:
                continue
            
            # Encryption analysis
            auth = data.get('security', 'Unknown')
            if 'WEP' in auth:
                enc_count["WEP"] += 1
            elif 'WPA3' in auth:
                enc_count["WPA3"] += 1
            elif 'WPA2' in auth:
                enc_count["WPA2"] += 1
            elif 'WPA' in auth:
                enc_count["WPA"] += 1
            elif 'Open' in auth or 'None' in auth:
                enc_count["Open"] += 1
            else:
                enc_count["Unknown"] += 1
            
            # Signal strength bands
            sig = data.get('signal', 0)
            if sig >= 80:
                signal_bands["Excellent (80-100%)"] += 1
            elif sig >= 60:
                signal_bands["Good (60-79%)"] += 1
            elif sig >= 40:
                signal_bands["Fair (40-59%)"] += 1
            elif sig >= 20:
                signal_bands["Weak (20-39%)"] += 1
            else:
                signal_bands["Poor (<20%)"] += 1
            
            # Frequency bands
            freq = data.get('frequency_band', 'Unknown')
            if freq in frequency_bands:
                frequency_bands[freq] += 1
            
            # Risk levels
            risk_level, _, _, _ = self.analyze_encryption_security(auth)
            if 'CRITICAL' in risk_level:
                risk_levels["CRITICAL"] += 1
            elif 'HIGH' in risk_level:
                risk_levels["HIGH"] += 1
            elif 'MEDIUM' in risk_level:
                risk_levels["MEDIUM"] += 1
            elif 'LOW' in risk_level:
                risk_levels["LOW"] += 1
            else:
                risk_levels["SECURE"] += 1
            
            # Device types
            device_type = data.get('type', 'Unknown')
            device_types[device_type] = device_types.get(device_type, 0) + 1
        
        # Calculate averages
        avg_signal = sum(d['signal'] for d in self.networks.values()) / len(self.networks) if self.networks else 0
        
        # Build display
        stats_text = f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                        📊 NETWORK STATISTICS ANALYSIS 📊                      ║
║                      Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
╚═══════════════════════════════════════════════════════════════════════════════╝

📡 OVERALL SCAN SUMMARY
─────────────────────────────────────────────────────────────────────────────
  Total Networks Detected: {total_networks}
  Average Signal Strength: {avg_signal:.1f}%
  Total Scans: {self.packet_count}

🔐 ENCRYPTION BREAKDOWN
─────────────────────────────────────────────────────────────────────────────
"""
        
        for enc_type, count in enc_count.items():
            percent = (count / total_networks * 100) if total_networks > 0 else 0
            bar = "█" * int(percent / 5) + "░" * (20 - int(percent / 5))
            
            if enc_type == "Open":
                tag = "critical"
                icon = "⚠️"
            elif enc_type == "WEP":
                tag = "critical"
                icon = "🔴"
            elif enc_type == "WPA":
                tag = "warning"
                icon = "🟡"
            elif enc_type == "WPA3":
                tag = "secure"
                icon = "🟢"
            else:
                tag = "info"
                icon = "⚪"
            
            stats_text += f"  {icon} {enc_type:8} │ {bar} {count:3} ({percent:5.1f}%)\n"
        
        stats_text += f"""
📊 SIGNAL STRENGTH DISTRIBUTION
─────────────────────────────────────────────────────────────────────────────
"""
        
        for band, count in signal_bands.items():
            percent = (count / total_networks * 100) if total_networks > 0 else 0
            bar = "█" * int(percent / 5) + "░" * (20 - int(percent / 5))
            
            if "Excellent" in band:
                tag = "secure"
            elif "Good" in band:
                tag = "secure"
            elif "Fair" in band:
                tag = "warning"
            else:
                tag = "critical"
            
            stats_text += f"  {band:20} │ {bar} {count:3} ({percent:5.1f}%)\n"
        
        stats_text += f"""
🌍 FREQUENCY BANDS
─────────────────────────────────────────────────────────────────────────────
"""
        
        for freq, count in frequency_bands.items():
            percent = (count / total_networks * 100) if total_networks > 0 else 0
            stats_text += f"  {freq:15} │ {count:3} networks ({percent:5.1f}%)\n"
        
        stats_text += f"""
🛡️ SECURITY RISK ASSESSMENT
─────────────────────────────────────────────────────────────────────────────
"""
        
        risk_order = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "SECURE"]
        for risk in risk_order:
            count = risk_levels[risk]
            percent = (count / total_networks * 100) if total_networks > 0 else 0
            
            if risk == "CRITICAL":
                icon = "🔴"
            elif risk == "HIGH":
                icon = "🟠"
            elif risk == "MEDIUM":
                icon = "🟡"
            elif risk == "LOW":
                icon = "🟢"
            else:
                icon = "✅"
            
            stats_text += f"  {icon} {risk:10} │ {count:3} networks ({percent:5.1f}%)\n"
        
        stats_text += f"""
🏠 DEVICE TYPE DISTRIBUTION
─────────────────────────────────────────────────────────────────────────────
"""
        
        for device_type in sorted(device_types.keys(), key=lambda x: device_types[x], reverse=True):
            count = device_types[device_type]
            percent = (count / total_networks * 100) if total_networks > 0 else 0
            stats_text += f"  {device_type:30} │ {count:3} ({percent:5.1f}%)\n"
        
        stats_text += f"""
📈 KEY INSIGHTS
─────────────────────────────────────────────────────────────────────────────
"""
        
        # Generate insights
        insights = []
        
        if enc_count["Open"] > 0:
            insights.append(f"  ⚠️  {enc_count['Open']} UNENCRYPTED networks detected - HIGH RISK!")
        
        if enc_count["WEP"] > 0:
            insights.append(f"  🔴 {enc_count['WEP']} WEP networks - CRITICAL VULNERABILITY!")
        
        if risk_levels["CRITICAL"] > 0:
            insights.append(f"  🛑 {risk_levels['CRITICAL']} networks with CRITICAL vulnerabilities")
        
        if signal_bands["Excellent (80-100%)"] > 0:
            insights.append(f"  📶 {signal_bands['Excellent (80-100%)']} strong networks detected")
        
        if frequency_bands["5GHz"] > frequency_bands["2.4GHz"]:
            insights.append(f"  📡 5GHz networks dominate ({frequency_bands['5GHz']} vs {frequency_bands['2.4GHz']} 2.4GHz)")
        
        if len(insights) == 0:
            insights.append("  ✅ No critical issues detected")
        
        for insight in insights:
            stats_text += insight + "\n"
        
        stats_text += f"\n{'═' * 80}\n"
        
        # Insert text with appropriate tags
        self.stats_display.insert("end", stats_text)
        self.stats_display.config(state="disabled")
    
    def whitelist_network(self, bssid):
        """Add network to whitelist"""
        self.whitelisted.add(bssid)
        messagebox.showinfo("Whitelisted", f"Network {bssid} added to whitelist")
        self.update_threat_display()
    
    def start_scan(self):
        """Start continuous live scanning"""
        if self.is_scanning:
            return
        
        self.is_scanning = True
        self.packet_count = 0
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.status_label.config(text="[SCANNING] Networks acquired. Processing...", fg="#ffff00")
        self.networks.clear()
        self.signal_history.clear()
        self.log_event("SCAN", "Scan started")
        
        def scan():
            while self.is_scanning:
                self.scan_wifi_netsh()
                time.sleep(2)
        
        self.scan_thread = threading.Thread(target=scan, daemon=True)
        self.scan_thread.start()
    
    def calculate_threat_level(self):
        """Calculate overall threat level based on detected networks"""
        if not self.networks:
            return 0
        
        critical_count = 0
        for bssid, data in self.networks.items():
            security = data.get('security', 'Unknown').upper()
            # Critical: Open networks or WEP encryption
            if 'OPEN' in security or 'WEP' in security:
                critical_count += 1
        
        self.critical_networks_count = critical_count
        
        if critical_count >= 5:
            return 2  # CRITICAL
        elif critical_count >= 2:
            return 1  # WARNING
        else:
            return 0  # SAFE
    
    def update_threat_display(self):
        """Update the threat indicator display"""
        try:
            self.threat_level = self.calculate_threat_level()
            self.threat_counter = (self.threat_counter + 1) % 30
            
            threat_text = ["[ SAFE ]", "[ WARNING ]", "[ CRITICAL ]"][self.threat_level]
            threat_color = ["#00ff00", "#ffff00", "#ff0000"][self.threat_level]
            
            # Pulsing effect for threat levels
            if self.threat_level > 0 and self.threat_counter % 2 == 0:
                threat_color_alt = ["#00ff00", "#ff6600", "#660000"][self.threat_level]
                self.threat_indicator.config(text=threat_text, fg=threat_color_alt)
            else:
                self.threat_indicator.config(text=threat_text, fg=threat_color)
            
            self.critical_label.config(text=f"CRITICAL: {self.critical_networks_count}")
        except Exception as e:
            pass
    
    def update_audio_visualizer(self):
        """Update the frequency visualizer based on wave intensity"""
        try:
            self.visualizer_canvas.delete("all")
            
            # Generate 5 frequency bars based on wave intensity and network count
            bar_width = 12
            bar_spacing = 2
            max_height = 18
            
            # Use different frequencies based on network count and signal activity
            network_count = len(self.networks)
            freq_heights = [
                (network_count * 2 + self.packet_count) % max_height,
                (network_count * 1.5 + self.packet_count // 2) % max_height,
                (network_count * 2.5) % max_height,
                (network_count * 1 + self.packet_count // 3) % max_height,
                (network_count * 2 + self.packet_count // 2) % max_height
            ]
            
            colors = ["#00ff00", "#00ffff", "#ff00ff", "#ffff00", "#ff0088"]
            
            for i, height in enumerate(freq_heights):
                if height == 0:
                    height = 2  # Minimum visible height
                x = i * (bar_width + bar_spacing) + 2
                y = max_height - height + 1
                self.visualizer_canvas.create_rectangle(
                    x, y, x + bar_width, max_height + 1,
                    fill=colors[i], outline=colors[i]
                )
        except Exception as e:
            pass
    
    def update_vulnerability_display(self):
        """Update vulnerability analyzer tab with detailed threat analysis (optimized with caching)"""
        try:
            # Create cache key from current networks - only update if changed
            network_keys = tuple(sorted((ssid, data.get('encryption'), data.get('signal')) 
                                        for ssid, data in self.networks.items()))
            
            if network_keys == self.vuln_display_cache_key and self.networks:
                return  # Data hasn't changed, skip update to prevent scrollbar bouncing
            
            self.vuln_display_cache_key = network_keys
            
            # Save current scroll position
            scroll_pos = self.vuln_display.yview()
            
            self.vuln_display.config(state="normal")
            self.vuln_display.delete("1.0", "end")
            
            if not self.networks:
                self.vuln_display.insert("end", "⏳ AWAITING SCAN DATA...\n", "info")
                self.vuln_display.config(state="disabled")
                return
            
            # Header
            self.vuln_display.insert("end", "╔════════════════════════════════════════╗\n", "header")
            self.vuln_display.insert("end", "║    VULNERABILITY ANALYSIS MATRIX       ║\n", "header")
            self.vuln_display.insert("end", "╚════════════════════════════════════════╝\n\n", "header")
            
            # Count vulnerabilities
            critical_count = 0
            high_count = 0
            medium_count = 0
            secure_count = 0
            
            # Analyze each network
            for ssid, data in sorted(self.networks.items(), key=lambda x: x[1]['signal'], reverse=True):
                bssid = data.get('bssid', ssid)
                encryption = data.get('encryption', 'UNKNOWN')
                signal = data.get('signal', 0)
                
                # Determine threat level
                threat = "SECURE"
                color_tag = "secure"
                
                if encryption == "Open":
                    threat = "CRITICAL - NO ENCRYPTION"
                    color_tag = "critical"
                    critical_count += 1
                elif encryption == "WEP":
                    threat = "CRITICAL - DEPRECATED WEP"
                    color_tag = "critical"
                    critical_count += 1
                elif encryption == "WPA":
                    threat = "HIGH - WEAK WPA"
                    color_tag = "warning"
                    high_count += 1
                elif encryption == "WPA2":
                    threat = "MEDIUM - WPA2 (OK)"
                    color_tag = "warning"
                    medium_count += 1
                elif encryption == "WPA3":
                    threat = "SECURE - WPA3"
                    color_tag = "secure"
                    secure_count += 1
                
                # Add analysis entry
                self.vuln_display.insert("end", f"▶ {ssid[:32]}\n", color_tag)
                self.vuln_display.insert("end", f"  Encryption: {encryption} → {threat}\n", color_tag)
                self.vuln_display.insert("end", f"  Signal: {signal}dBm | BSSID: {bssid}\n", "info")
                
                # Show exploitation vectors if vulnerable
                if threat.startswith("CRITICAL"):
                    self.vuln_display.insert("end", "  🔓 VECTORS: ", "critical")
                    if encryption == "Open":
                        self.vuln_display.insert("end", "Passive listening | ARP spoofing | DHCP starvation\n", "critical")
                    else:
                        self.vuln_display.insert("end", "Brute force | Dictionary attack | WPS crack\n", "critical")
                elif threat.startswith("HIGH"):
                    self.vuln_display.insert("end", "  ⚠️  VECTORS: ", "warning")
                    self.vuln_display.insert("end", "Weak handshake capture | TKIP weakness\n", "warning")
                elif threat.startswith("MEDIUM"):
                    self.vuln_display.insert("end", "  ℹ️  VECTORS: ", "info")
                    self.vuln_display.insert("end", "KRACK exploit (requires specific setup)\n", "info")
                
                self.vuln_display.insert("end", "\n")
            
            # Summary section
            self.vuln_display.insert("end", "╔════════════════════════════════════════╗\n", "header")
            self.vuln_display.insert("end", "║          NETWORK SUMMARY                ║\n", "header")
            self.vuln_display.insert("end", "╚════════════════════════════════════════╝\n", "header")
            
            self.vuln_display.insert("end", f"Total Networks:    {len(self.networks)}\n", "info")
            self.vuln_display.insert("end", f"🔴 CRITICAL:       {critical_count}\n", "critical")
            self.vuln_display.insert("end", f"🟡 HIGH RISK:      {high_count}\n", "warning")
            self.vuln_display.insert("end", f"🟠 MEDIUM:         {medium_count}\n", "warning")
            self.vuln_display.insert("end", f"🟢 SECURE:         {secure_count}\n", "secure")
            
            # Risk assessment
            self.vuln_display.insert("end", "\n")
            if critical_count >= 2:
                self.vuln_display.insert("end", "⚠️  OVERALL RISK: CRITICAL ENVIRONMENT\n", "critical")
                self.vuln_display.insert("end", "Multiple unencrypted networks detected!\n", "critical")
            elif critical_count >= 1 or high_count >= 3:
                self.vuln_display.insert("end", "⚠️  OVERALL RISK: HIGH SEVERITY\n", "warning")
                self.vuln_display.insert("end", "Vulnerable networks present.\n", "warning")
            elif high_count >= 1 or medium_count >= 5:
                self.vuln_display.insert("end", "ℹ️  OVERALL RISK: MEDIUM\n", "info")
                self.vuln_display.insert("end", "Some networks require attention.\n", "info")
            else:
                self.vuln_display.insert("end", "✓ OVERALL RISK: LOW\n", "secure")
                self.vuln_display.insert("end", "Most networks appear secure.\n", "secure")
            
            self.vuln_display.config(state="disabled")
            
            # Restore scroll position
            try:
                self.vuln_display.yview_moveto(scroll_pos[0])
            except:
                pass  # If scroll position can't be restored, let it go to top
                
        except Exception as e:
            pass
    
    def schedule_update(self):
        """Update display in real-time at 30 FPS"""
        # Update animation timers for holographic effects - only if effects enabled
        if self.effects_enabled:
            speed_mult = self.effects_speed
            self.breathe_phase = (self.breathe_phase + speed_mult) % 60
            self.glitch_counter = (self.glitch_counter + speed_mult) % 30
            self.scan_spinner = (self.scan_spinner + speed_mult) % 4
            self.stats_pulse = (self.stats_pulse + speed_mult) % 20
            self.scanline_phase = (self.scanline_phase + speed_mult) % 30  # CRT effect
            self.digital_glitch = (self.digital_glitch + speed_mult) % 100  # Glitch effect
            self.stats_pulse = (self.stats_pulse + speed_mult) % 20
        
        # Apply rotating scan indicator when scanning
        spinner_chars = ["⠋", "⠙", "⠹", "⠸"]
        if self.is_scanning:
            scan_text = f"{spinner_chars[int(self.scan_spinner) % 4]} SCANNING"
        else:
            scan_text = "▶ INITIATE"
        self.btn_start.config(text=scan_text)
        
        # Apply ENHANCED glitch effect to header title (more dramatic)
        glitch_patterns = [
            "⚡ NEXUS // WIFI SCANNER // NIGHT CITY ⚡",
            "⚡ NEX░S ▓▓ WIFI SCANNER ▓▓ CITY ⚡",
            "⚡ NEXUS // ▒▒▒▒ SCANNER // NIGHT CITY ⚡",
            "⚡ █████ // WIFI SCANNER // ████ ⚡",
        ]
        glitch_idx = int(self.glitch_counter) % len(glitch_patterns) if self.effects_enabled else 0
        glitch_text = glitch_patterns[glitch_idx]
        self.header_text.config(text=glitch_text)
        
        # DANGER ZONE PULSE - Enhanced threat indication
        if self.effects_enabled:
            self.danger_pulse = (self.danger_pulse + 1) % 30
        danger_intensity = abs(math.sin(self.danger_pulse / 15.0)) if self.effects_enabled else 0.0
        
        # Pulsing stats tab background when updating
        if self.effects_enabled:
            if self.stats_pulse < 10:
                pulse_opacity = self.stats_pulse / 10.0
            else:
                pulse_opacity = (20 - self.stats_pulse) / 10.0
        else:
            pulse_opacity = 0.0
        
        # Apply subtle color pulse to stats display (green glow effect)
        if pulse_opacity > 0.5:
            self.stats_display.config(bg="#0a1620")  # Darker when pulse is high
        else:
            self.stats_display.config(bg="#0a0e27")  # Normal when pulse is low
        
        # Apply threat alert border flash (red border with intensity)
        if self.effects_enabled and self.border_flash > 0:
            # Flash red border with intensity
            intensity = int(255 * (self.border_flash / 10.0))
            if self.border_flash % 2 == 0:
                self.root.configure(bg="#ff0000")
            else:
                self.root.configure(bg="#330000")
            self.border_flash -= 1
        else:
            self.root.configure(bg="#000000")
        
        if self.is_scanning:
            self.update_display()
            self.update_network_selector()
            self.update_threat_display()
            self.update_audio_visualizer()
            self.update_vulnerability_display()
        else:
            # Even when not scanning, update visualizers
            self.update_threat_display()
            self.update_audio_visualizer()
            self.update_vulnerability_display()
        
        self.root.after(self.update_interval, self.schedule_update)
    
    def stop_scan(self):
        self.is_scanning = False
        self.audio_playing = False
        self.status_label.config(text=f"[HALTED] {len(self.networks)} NETWORKS FOUND", fg="#00ff88")
        self.btn_stop.config(state="disabled")
        self.btn_start.config(state="normal")
        self.log_event("SCAN", f"Scan stopped - {len(self.networks)} networks found")
    
    def update_display(self):
        """Update UI with current network data"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Build SSID to BSSID mapping
        self.ssid_to_bssid = {}
        
        # Store signal history
        for ssid, data in self.networks.items():
            self.signal_history[ssid].append(data['signal'])
            if len(self.signal_history[ssid]) > 20:
                self.signal_history[ssid].pop(0)
            
            # Map display SSID to BSSID for audio selection
            display_ssid = data.get('ssid', ssid)
            self.ssid_to_bssid[display_ssid] = ssid
        
        for ssid, data in sorted(self.networks.items(), key=lambda x: x[1]['signal'], reverse=True):
            # Skip hidden devices
            bssid = data.get('bssid', ssid)
            if bssid in self.hidden_devices:
                continue
            
            sig = data['signal']
            network_type = data.get('type', '📶 PRIVATE')
            distance = data.get('distance', '~?')
            display_ssid = data.get('ssid', ssid[:50])  # Use ssid field if available
            
            # Create signal bar
            bar_length = int(sig / 5)
            signal_bar = "█" * bar_length + "░" * (20 - bar_length)
            
            if sig >= 80:
                tags = ("excellent",)
            elif sig >= 60:
                tags = ("good",)
            elif sig >= 40:
                tags = ("fair",)
            else:
                tags = ("weak",)
            
            self.tree.insert("", "end", 
                           values=(network_type, display_ssid[:50], f"{signal_bar} {sig}%", distance), 
                           tags=tags)
        
        self.tree.tag_configure("excellent", foreground="#00ff00")
        self.tree.tag_configure("good", foreground="#00ffff")
        self.tree.tag_configure("fair", foreground="#ffff00")
        self.tree.tag_configure("weak", foreground="#ff0088")
        
        # Threat detection always runs (lightweight)
        self.detect_threats()
        
        # Animate alert flash when critical networks detected
        if self.alert_flash > 0:
            if self.alert_flash % 2 == 0:
                self.threat_text.config(bg="#330000", fg="#ff0000")  # Bright red
            else:
                self.threat_text.config(bg="#000000", fg="#ff0000")  # Normal
            self.alert_flash -= 1
        
        # Live security audit report generation (throttled every 2 seconds for performance)
        current_time = time.time()
        if current_time - self.last_report_update >= self.report_update_interval:
            self.generate_security_report()
            self.update_statistics_display()  # Update stats at same interval
            self.last_report_update = current_time
        
        self.draw_radar()
        self.draw_matrix_rain()  # Draw Matrix effect in the gap
        self.stats_label.config(text=f"NETWORKS: {len(self.networks)} | SCANS: {self.packet_count}")
    
    def draw_radar(self):
        """Draw animated cyberpunk radar with distance measurements and zoomable grid"""
        self.radar_canvas.delete("all")
        self.network_positions = {}  # Reset click detection
        
        # Get current color scheme
        colors = self.get_radar_colors()
        
        w = self.radar_canvas.winfo_width()
        h = self.radar_canvas.winfo_height()
        
        if w < 2: w = 500
        if h < 2: h = 500
        
        # HOLOGRAPHIC EFFECT: Breathing grid pulse
        pulse_intensity = int(10 * math.sin(self.breathe_phase / 15))
        # Calculate grid color based on mode
        base_grid = colors["grid"]
        # Parse the hex color and adjust for pulse
        grid_color = base_grid  # Use base grid color
        
        # Draw background grid pattern for cyberpunk feel
        grid_spacing = 40
        for x in range(0, w, grid_spacing):
            self.radar_canvas.create_line(x, 0, x, h, fill=grid_color, width=1)
        for y in range(0, h, grid_spacing):
            self.radar_canvas.create_line(0, y, w, y, fill=grid_color, width=1)
        
        # Draw diagonal grid lines for extra cyber effect
        for x in range(-h, w, grid_spacing):
            self.radar_canvas.create_line(x, 0, x + h, h, fill=colors["grid_diagonal"], width=1)
            self.radar_canvas.create_line(x + h, 0, x, h, fill=colors["grid_diagonal"], width=1)
        
        cx, cy = w // 2, h // 2
        # Apply pan offset to center
        cx += self.radar_pan_x
        cy += self.radar_pan_y
        r = (min(w, h) // 2 - 50) * self.radar_zoom  # Apply zoom
        
        # DRAW SIGNAL STRENGTH HEATMAP (if enabled)
        if self.show_heatmap and self.networks:
            self.draw_heatmap(cx, cy, r, w, h)
        
        # Animated rotation
        self.rotation_angle = (self.rotation_angle + 5) % 360
        
        # Draw distance rings with measurements
        distance_values = [50, 100, 150, 200]  # Feet
        for dist_ft in distance_values:
            radius = r * (dist_ft / 200.0)
            # Main ring
            self.radar_canvas.create_oval(cx - radius, cy - radius,
                                         cx + radius, cy + radius,
                                         outline=colors["secondary"], width=2)
            # Glow effect - semi-transparent outer ring
            self.radar_canvas.create_oval(cx - radius - 2, cy - radius - 2,
                                         cx + radius + 2, cy + radius + 2,
                                         outline=colors["grid_light"], width=1)
            # Label with distance
            label_text = f"[{dist_ft}ft]"
            self.radar_canvas.create_text(cx + radius - 20, cy - 15, text=label_text, 
                                         fill=colors["secondary"], font=("Courier New", 8, "bold"))
        
        # HOLOGRAPHIC EFFECT: Breathing crosshairs
        crosshair_size = 20 + 5 * math.sin(self.breathe_phase / 10)
        self.radar_canvas.create_line(cx - crosshair_size, cy, cx + crosshair_size, cy, 
                                     fill=colors["primary"], width=2)
        self.radar_canvas.create_line(cx, cy - crosshair_size, cx, cy + crosshair_size, 
                                     fill=colors["primary"], width=2)
        
        # Draw center point marker - with breathing pulse
        pulse_size = 8 + 3 * math.sin(self.breathe_phase / 12)
        self.radar_canvas.create_oval(cx - pulse_size, cy - pulse_size,
                                     cx + pulse_size, cy + pulse_size,
                                     fill=colors["primary"], outline=colors["primary"], width=3)
        self.radar_canvas.create_oval(cx - 12, cy - 12, cx + 12, cy + 12, fill="", outline=colors["primary"], width=1)
        self.radar_canvas.create_text(cx, cy + 20, text="[YOU]", fill=colors["primary"], font=("Courier New", 9, "bold"))
        
        # Draw rotating scan line - brighter and wider
        angle_rad = self.rotation_angle * 3.14159 / 180
        end_x = cx + r * math.cos(angle_rad)
        end_y = cy + r * math.sin(angle_rad)
        self.radar_canvas.create_line(cx, cy, end_x, end_y, fill=colors["primary"], width=3)
        # Glow effect on scan line
        self.radar_canvas.create_line(cx, cy, end_x, end_y, fill=colors["accent"], width=1)
        
        # Draw networks with SOUND WAVES
        current_time = time.time()
        for i, (bssid, data) in enumerate(list(self.networks.items())[:16]):
            sig = data['signal']
            distance_num = data.get('distance_num', 100)
            distance_text = data.get('distance', '~?')
            network_type = data.get('type', '📶')
            display_ssid = data.get('ssid', bssid)  # Use the ssid display field
            
            # Position based on DISTANCE (affected by zoom)
            max_distance = 200
            position_ratio = min(distance_num / max_distance, 1.0)
            
            angle = (i * 22.5 - 90) * 3.14159 / 180
            dist = r * position_ratio
            x = cx + dist * math.cos(angle)
            y = cy + dist * math.sin(angle)
            
            # Cache position for click detection (use bssid as key for radar)
            self.network_positions[bssid] = (x, y)
            
            # Color based on signal - adapt to current profile
            if self.current_profile == "sleek_pro":
                # Sleek pro uses different signal colors
                if sig >= 80:
                    color = "#00ff00"
                    glow_color = "#00cc88"
                elif sig >= 60:
                    color = "#00ccff"
                    glow_color = "#0099cc"
                elif sig >= 40:
                    color = "#ffaa00"
                    glow_color = "#ff8800"
                else:
                    color = "#ff6600"
                    glow_color = "#ff4400"
            else:
                # Neon colors (apply theme colors)
                base_color = colors["primary"]
                accent_color = colors["accent"]
                if sig >= 80:
                    color = base_color
                    glow_color = colors["secondary"]
                elif sig >= 60:
                    color = colors["secondary"]
                    glow_color = colors["accent"]
                elif sig >= 40:
                    color = colors["accent"]
                    glow_color = colors["primary"]
                else:
                    color = "#ff0088"
                    glow_color = "#ff3399"
            
            # DRAW SOUND WAVES - Expanding circles radiating from network
            if self.wave_intensity > 0 and sig >= 60:  # Only for stronger networks
                wave_speed = (sig / 100.0) * 25 * self.wave_intensity
                
                # Only draw 1-2 waves to reduce lag
                for wave_num in range(1, 3):
                    wave_phase = (current_time * wave_speed + wave_num * 15) % 60
                    if 0 <= wave_phase <= 40:
                        wave_radius = (wave_phase / 40) * 35
                        self.radar_canvas.create_oval(
                            x - wave_radius, y - wave_radius,
                            x + wave_radius, y + wave_radius,
                            outline=color, width=1
                        )
            
            # Draw pulsing circle with glow (larger for visibility when zoomed)
            pulse = 8 + 6 * math.sin(current_time * 3 + i)
            # Outer glow
            self.radar_canvas.create_oval(x-pulse-3, y-pulse-3, x+pulse+3, y+pulse+3, 
                                         outline=glow_color, width=1)
            # Main circle
            self.radar_canvas.create_oval(x-pulse, y-pulse, x+pulse, y+pulse, 
                                         fill=color, outline=color, width=2)
            
            # Draw device type icon
            self.radar_canvas.create_text(x, y, text=network_type, 
                                         font=("Courier New", 10, "bold"), fill="#ffffff")
            
            # Label with SSID name, signal, security, and distance
            radar_display_ssid = display_ssid[:15] if len(display_ssid) > 15 else display_ssid
            label = f"{network_type} {sig}%\n{radar_display_ssid}\n{distance_text}"
            # Draw shadow first for readability
            self.radar_canvas.create_text(x+36, y-4, text=label, 
                                         font=("Courier New", 7, "bold"), justify="left", fill="#000000")
            # Draw main text
            self.radar_canvas.create_text(x+35, y-5, text=label, 
                                         font=("Courier New", 7, "bold"), justify="left", fill="#ffffff")
        
        # Draw pan/drag hint if zoomed in
        if self.radar_zoom > 1.5:
            self.radar_canvas.create_text(w - 80, h - 20, text="[Drag to pan]", 
                                         fill="#00ff88", font=("Courier New", 7))
        
        # CRT SCANLINES REMOVED - Was making radar text unreadable
    
    def export_csv(self):
        if not self.networks:
            messagebox.showwarning("No Data", "No networks detected yet")
            return
        
        filename = f"wifi_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        try:
            with open(filename, 'w') as f:
                f.write("SSID,Signal(%),Position,Channel,Time\n")
                for ssid, data in self.networks.items():
                    f.write(f"{ssid},{data['signal']},0,{data['channel']},{datetime.now()}\n")
            messagebox.showinfo("Success", f"Exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def clear_data(self):
        """Clear all collected data"""
        self.networks.clear()
        self.packet_count = 0
        self.update_display()
        messagebox.showinfo("Cleared", "All data cleared")
    
    def on_close(self):
        self.is_scanning = False
        self.audio_playing = False
        time.sleep(0.2)
        self.root.destroy()
    
    def update_network_selector(self):
        """Update network dropdown list"""
        try:
            current = self.network_select.get()
            networks = sorted([ssid for ssid in self.networks.keys()])
            self.network_select['values'] = networks
            if current and current in networks:
                self.network_select.set(current)
        except:
            pass
    
    def on_radar_click(self, event):
        """Handle radar canvas clicks to show network details and start hydrophone"""
        # Start drag tracking
        self.radar_drag_start = (event.x, event.y)
        
        click_x, click_y = event.x, event.y
        
        # Find if click is near a network dot (within 20 pixels)
        for bssid, (net_x, net_y) in self.network_positions.items():
            distance = math.sqrt((click_x - net_x)**2 + (click_y - net_y)**2)
            if distance < 20:
                # Clear drag start since we're clicking a network, not dragging
                self.radar_drag_start = None
                # Show details
                self.show_network_details(bssid)
                # Auto-start hydrophone for this network
                display_ssid = self.networks[bssid].get('ssid', bssid)
                self.network_select.set(display_ssid)
                self.on_network_selected()
                return
    
    def draw_heatmap(self, cx, cy, r, w, h):
        """Draw enhanced signal strength heatmap on radar background
        
        Features:
        - Professional blue→cyan→green→yellow→red color gradient
        - Network-specific or all-network visualization
        - Fast rendering with optimized grid
        - Color legend showing signal strength scale
        """
        if not self.show_heatmap:
            return
        
        # Balanced grid size: 18px provides good detail while staying smooth
        grid_size = 18
        
        # Determine which networks to show
        networks_to_show = {}
        if self.heatmap_selected_network is None:
            # Show all networks
            networks_to_show = self.networks
        else:
            # Show only selected network
            if self.heatmap_selected_network in self.networks:
                networks_to_show = {self.heatmap_selected_network: self.networks[self.heatmap_selected_network]}
        
        if not networks_to_show:
            return
        
        # Pre-calculate network positions for efficiency
        net_positions = []
        for bssid, data in networks_to_show.items():
            sig = data['signal']
            distance_num = data.get('distance_num', 100)
            try:
                angle = (list(self.networks.keys()).index(bssid) * 22.5 - 90) * 3.14159 / 180
            except:
                continue
            dist = r * min(distance_num / 200.0, 1.0)
            net_x = cx + dist * math.cos(angle)
            net_y = cy + dist * math.sin(angle)
            net_positions.append((net_x, net_y, sig))
        
        if not net_positions:
            return
        
        # Fast heatmap: use linear distance falloff instead of Gaussian (much faster)
        influence_radius = 120  # pixels
        
        for gx in range(0, w, grid_size):
            for gy in range(0, h, grid_size):
                cell_cx = gx + grid_size // 2
                cell_cy = gy + grid_size // 2
                
                # Find strongest signal influencing this cell
                max_signal = 0
                
                for net_x, net_y, sig in net_positions:
                    dx = cell_cx - net_x
                    dy = cell_cy - net_y
                    cell_dist = math.sqrt(dx*dx + dy*dy)
                    
                    # Fast linear falloff instead of expensive Gaussian
                    if cell_dist < influence_radius:
                        # Simple linear: signal decreases with distance
                        influence = sig * (1.0 - cell_dist / influence_radius)
                        max_signal = max(max_signal, influence)
                
                # Render cell with color based on signal
                if max_signal > 2:  # Only show if meaningful signal
                    color = self.get_signal_color(max_signal)
                    self.radar_canvas.create_rectangle(
                        gx, gy, gx + grid_size, gy + grid_size,
                        fill=color, outline="", stipple="gray50"
                    )
        
        # Draw legend showing signal strength scale
        self._draw_heatmap_legend(w, h)
    
    def _draw_heatmap_legend(self, w, h):
        """Draw color legend for heatmap (bottom right)"""
        legend_x = w - 120
        legend_y = h - 110
        legend_width = 100
        legend_height = 20
        
        # Draw legend background
        self.radar_canvas.create_rectangle(
            legend_x - 5, legend_y - 15, legend_x + legend_width + 5, legend_y + legend_height + 35,
            fill="#000000", outline="#00ff00", width=1
        )
        
        # Draw title
        self.radar_canvas.create_text(
            legend_x + legend_width // 2, legend_y - 5,
            text="Signal Strength", fill="#00ff00", font=("Courier New", 8, "bold")
        )
        
        # Draw color gradient bar with key points
        gradient_points = [
            (0, "#0000ff", "0%"),
            (25, "#00ffff", "25%"),
            (50, "#00ff00", "50%"),
            (75, "#ffff00", "75%"),
            (100, "#ff0000", "100%")
        ]
        
        bar_segment_width = legend_width // 5
        for i, (percent, color, label) in enumerate(gradient_points):
            x = legend_x + i * bar_segment_width
            # Draw color block
            self.radar_canvas.create_rectangle(
                x, legend_y, x + bar_segment_width, legend_y + legend_height,
                fill=color, outline="#666666", width=1
            )
            # Draw percentage label
            self.radar_canvas.create_text(
                x + bar_segment_width // 2, legend_y + legend_height + 10,
                text=label, fill="#00ff00", font=("Courier New", 7)
            )
        
        # Draw legend info
        if self.heatmap_selected_network:
            for bssid, data in self.networks.items():
                if bssid == self.heatmap_selected_network:
                    network_name = data.get('ssid', bssid)[:20]
                    mode_text = f"Network: {network_name}"
                    break
        else:
            mode_text = "All Networks"
        
        self.radar_canvas.create_text(
            legend_x + legend_width // 2, legend_y + legend_height + 25,
            text=mode_text, fill="#00ff00", font=("Courier New", 7, "italic")
        )
    
    def show_network_context_menu(self, event):
        """Right-click context menu for network list"""
        # Get the item at the click position
        item = self.tree.identify('item', event.x, event.y)
        if not item:
            return
        
        # Get the values from the selected row (TYPE, Network, SIGNAL, DISTANCE)
        values = self.tree.item(item, 'values')
        if len(values) < 2:
            return
        
        display_ssid = values[1]
        
        # Find the BSSID from ssid_to_bssid mapping
        bssid = self.ssid_to_bssid.get(display_ssid)
        if not bssid:
            return
        
        # Create context menu
        menu = tk.Menu(self.root, tearoff=0, bg="#1a1f3a", fg="#00ff00", 
                      activebackground="#ff00ff", activeforeground="#000000")
        
        # Check if already hidden
        is_hidden = bssid in self.hidden_devices
        action_text = "👁️ UNHIDE THIS DEVICE" if is_hidden else "🚫 HIDE THIS DEVICE"
        
        menu.add_command(label=action_text, 
                        command=lambda: self.toggle_hide_device(bssid, display_ssid))
        menu.add_separator()
        menu.add_command(label="📋 DETAILS", 
                        command=lambda: self.show_network_details(bssid))
        
        # Show menu at cursor
        menu.post(event.x_root, event.y_root)
    
    def toggle_hide_device(self, bssid, display_name):
        """Toggle device visibility"""
        if bssid in self.hidden_devices:
            self.hidden_devices.remove(bssid)
            messagebox.showinfo("Device Visible", f"'{display_name}' is now visible")
        else:
            self.hidden_devices.add(bssid)
            messagebox.showinfo("Device Hidden", f"'{display_name}' has been hidden from the list")
        
        self.update_display()
    
    def show_network_details(self, ssid):
        """Display detailed information about a network in a popup"""
        if ssid not in self.networks:
            return
        
        data = self.networks[ssid]
        display_ssid = data.get('ssid', ssid)  # Get the display name
        
        # Create details window
        details_win = tk.Toplevel(self.root)
        details_win.title(f"📡 Network Details: {display_ssid[:40]}")
        details_win.geometry("500x450")
        details_win.configure(bg="#0a0e27")
        
        # Content frame with scrollbar
        main_frame = tk.Frame(details_win, bg="#0a0e27")
        main_frame.pack(fill="both", expand=True)
        
        # Canvas for scrolling
        canvas = tk.Canvas(main_frame, bg="#0a0e27", highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#0a0e27")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        # Title
        title = tk.Label(scrollable_frame, text=f"🎯 {display_ssid}", font=("Courier New", 12, "bold"),
                        fg="#00ff00", bg="#0a0e27", wraplength=350)
        title.pack(anchor="w", pady=(0, 10))
        
        # Details with comprehensive info
        details_info = [
            ("🔌 Network Type", data.get('type', '📶 PRIVATE')),
            ("📊 Signal Strength", f"{data['signal']}%"),
            ("📏 Estimated Distance", data.get('distance', '~?')),
            ("📶 Frequency Band", data.get('frequency_band', 'Unknown')),
            ("🛰️ Channel", f"Channel {data.get('channel', '?')}"),
            ("🔐 Security", data.get('security', 'Unknown')),
            ("🏷️ BSSID (MAC)", data.get('bssid', 'Not detected')),
            ("⚡ Status", "🟢 ACTIVE" if data['signal'] >= 40 else "🔴 WEAK"),
        ]
        
        for label, value in details_info:
            # Label
            lbl = tk.Label(scrollable_frame, text=f"{label}:", font=("Courier New", 10, "bold"),
                          fg="#00ffff", bg="#0a0e27")
            lbl.pack(anchor="w", pady=5)
            
            # Value
            val = tk.Label(scrollable_frame, text=value, font=("Courier New", 10),
                          fg="#00ff00", bg="#0a0e27", wraplength=380)
            val.pack(anchor="w", padx=20, pady=(0, 8))
        
        # Signal strength visualization
        ttk.Label(scrollable_frame, text="📈 Signal Strength Bar:").pack(anchor="w", pady=(10, 5))
        bar_canvas = tk.Canvas(scrollable_frame, bg="#1a1f3a", height=30, highlightthickness=1,
                              highlightbackground="#00ffff", width=380)
        bar_canvas.pack(fill="x", pady=5)
        
        sig = data['signal']
        bar_width = (sig / 100.0) * 375
        if sig >= 80:
            bar_color = "#00ff00"
        elif sig >= 60:
            bar_color = "#00ffff"
        elif sig >= 40:
            bar_color = "#ffff00"
        else:
            bar_color = "#ff0088"
        
        bar_canvas.create_rectangle(2, 2, bar_width, 28, fill=bar_color, outline=bar_color)
        bar_canvas.create_text(190, 15, text=f"{sig}%", font=("Courier New", 10, "bold"),
                              fill="white")
        
        # Buttons
        btn_frame = tk.Frame(scrollable_frame, bg="#0a0e27")
        btn_frame.pack(fill="x", pady=(15, 0))
        
        if ssid not in self.network_select['values']:
            listen_btn = ttk.Button(btn_frame, text="🎧 Listen", 
                                   command=lambda: self.select_and_listen(ssid))
            listen_btn.pack(side="left", padx=5)
        
        close_btn = ttk.Button(btn_frame, text="✕ Close", command=details_win.destroy)
        close_btn.pack(side="left", padx=5)
    
    def select_and_listen(self, ssid):
        """Select a network and start listening"""
        self.network_select.set(ssid)
        self.on_network_selected()
    
    def show_netsh_output(self):
        """Display raw netsh output for debugging"""
        debug_win = tk.Toplevel(self.root)
        debug_win.title("🔧 DEBUG: Network Detection")
        debug_win.geometry("800x600")
        debug_win.configure(bg="#0a0e27")
        
        # Create notebook for different views
        debug_notebook = ttk.Notebook(debug_win)
        debug_notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab 1: Raw netsh output
        raw_frame = ttk.Frame(debug_notebook)
        debug_notebook.add(raw_frame, text="📋 Raw netsh Output")
        
        scrollbar1 = ttk.Scrollbar(raw_frame)
        scrollbar1.pack(side="right", fill="y")
        
        raw_text = tk.Text(raw_frame, bg="#1a1f3a", fg="#00ff00", 
                          yscrollcommand=scrollbar1.set, font=("Courier New", 8),
                          wrap="word")
        raw_text.pack(side="left", fill="both", expand=True)
        scrollbar1.config(command=raw_text.yview)
        raw_text.insert("1.0", self.last_netsh_output)
        raw_text.config(state="disabled")
        
        # Tab 2: Parsed networks
        parsed_frame = ttk.Frame(debug_notebook)
        debug_notebook.add(parsed_frame, text="✅ Parsed Networks")
        
        scrollbar2 = ttk.Scrollbar(parsed_frame)
        scrollbar2.pack(side="right", fill="y")
        
        parsed_text = tk.Text(parsed_frame, bg="#1a1f3a", fg="#00ff00", 
                             yscrollcommand=scrollbar2.set, font=("Courier New", 9),
                             wrap="word")
        parsed_text.pack(side="left", fill="both", expand=True)
        scrollbar2.config(command=parsed_text.yview)
        
        parsed_text.insert("1.0", f"Found {len(self.networks)} networks:\n\n")
        for ssid, data in sorted(self.networks.items()):
            parsed_text.insert("end", f"{'='*60}\n")
            parsed_text.insert("end", f"SSID: {ssid}\n")
            parsed_text.insert("end", f"  Signal: {data['signal']}%\n")
            parsed_text.insert("end", f"  Channel: {data.get('channel', 'N/A')}\n")
            parsed_text.insert("end", f"  BSSID: {data.get('bssid', 'Not detected')}\n")
            parsed_text.insert("end", f"  Security: {data.get('security', 'Unknown')}\n")
            parsed_text.insert("end", f"  Type: {data.get('type', 'N/A')}\n")
            parsed_text.insert("end", f"  Frequency: {data.get('frequency_band', 'Unknown')}\n")
            parsed_text.insert("end", f"  Distance: {data.get('distance', 'N/A')}\n")
        
        parsed_text.config(state="disabled")
        
        # Tab 3: Line analysis
        analysis_frame = ttk.Frame(debug_notebook)
        debug_notebook.add(analysis_frame, text="🔍 Line Analysis")
        
        scrollbar3 = ttk.Scrollbar(analysis_frame)
        scrollbar3.pack(side="right", fill="y")
        
        analysis_text = tk.Text(analysis_frame, bg="#1a1f3a", fg="#00ffff", 
                               yscrollcommand=scrollbar3.set, font=("Courier New", 8),
                               wrap="word")
        analysis_text.pack(side="left", fill="both", expand=True)
        scrollbar3.config(command=analysis_text.yview)
        
        # Show line-by-line analysis
        analysis_text.insert("1.0", "Analyzing netsh output line by line:\n\n")
        for i, line in enumerate(self.last_netsh_output.split('\n')[:50]):  # First 50 lines
            line_clean = line.strip()
            if line_clean:
                if 'SSID' in line:
                    analysis_text.insert("end", f"{i}: [SSID] {line_clean}\n", "important")
                elif 'BSSID' in line:
                    analysis_text.insert("end", f"{i}: [BSSID] {line_clean}\n", "important")
                elif 'Signal' in line:
                    analysis_text.insert("end", f"{i}: [SIGNAL] {line_clean}\n", "important")
                elif 'Channel' in line:
                    analysis_text.insert("end", f"{i}: [CHANNEL] {line_clean}\n", "important")
                elif 'Authentication' in line or 'Security' in line:
                    analysis_text.insert("end", f"{i}: [AUTH/SEC] {line_clean}\n", "important")
                else:
                    analysis_text.insert("end", f"{i}: {line_clean}\n")
        
        analysis_text.tag_config("important", foreground="#00ff00")
        analysis_text.config(state="disabled")
    
    def on_network_selected(self, event=None):
        """Handle network selection for hydrophone audio"""
        selected = self.network_select.get()
        if selected:
            # Look up BSSID from display SSID
            bssid = self.ssid_to_bssid.get(selected)
            if bssid and bssid in self.networks:
                self.selected_network = bssid  # Store BSSID for audio playback
                self.audio_playing = True
                self.audio_status.config(text=f"🎧 LISTENING: {selected[:20]}", foreground="#00ff00")
                # Start audio thread
                if self.audio_thread is None or not self.audio_thread.is_alive():
                    self.audio_thread = threading.Thread(target=self.play_network_audio, daemon=True)
                    self.audio_thread.start()
        else:
            self.selected_network = None
            self.audio_playing = False
            self.audio_status.config(text="[SILENT]", foreground="gray")
    
    def play_network_audio(self):
        """Generate and play audio for selected network (real-time sonar tracking)
        
        Audio represents:
        - Frequency (Hz): Signal strength (200-2000 Hz, higher = stronger)
        - Beep rate: Distance (faster = closer, slower = farther)
        - Morse-like clicks: Indicates specific distance band
        - Intensity slider: Controls beep volume and wave animation intensity
        """
        if not winsound:
            return
        
        last_distance = None
        while self.audio_playing and self.selected_network:
            try:
                if self.selected_network in self.networks:
                    data = self.networks[self.selected_network]
                    signal = data['signal']
                    distance_num = data.get('distance_num', 100)
                    
                    # FREQUENCY: Maps to signal strength (200-2000 Hz)
                    frequency = 200 + (signal / 100.0) * 1800
                    
                    # BEEP RATE: Inverse of distance (faster = closer, slower = farther)
                    max_distance = 200
                    distance_ratio = min(distance_num / max_distance, 1.0)
                    
                    # INTENSITY CONTROL: Slider affects beep duration and intensity
                    intensity_multiplier = self.wave_intensity  # 0.0 to 1.0
                    beep_duration = int((50 + (distance_ratio * 150)) * intensity_multiplier)
                    gap_duration = int((100 + (distance_ratio * 300)) * (1.0 - intensity_multiplier * 0.5))
                    
                    if beep_duration < 10:
                        beep_duration = 10  # Minimum audible duration
                    
                    base_freq = int(frequency)
                    sweep_freq = int(frequency * 0.9)
                    
                    # DISTANCE INDICATOR CLICKS - Play morse-like pattern based on distance
                    # 5ft: 3 quick clicks | 15ft: 2 clicks | 30ft: 1 click | 60ft+: no click
                    distance_clicks = 0
                    if distance_num <= 5:
                        distance_clicks = 3
                    elif distance_num <= 15:
                        distance_clicks = 2
                    elif distance_num <= 30:
                        distance_clicks = 1
                    
                    # Play distance indicator first (high pitch, short duration) - intensity affects volume
                    if distance_clicks > 0 and distance_num != last_distance:
                        click_freq = int(2800 * (0.8 + intensity_multiplier * 0.2))  # 2240-2800 Hz based on intensity
                        click_duration = int(40 * intensity_multiplier)
                        if click_duration < 10:
                            click_duration = 10
                        for _ in range(distance_clicks):
                            winsound.Beep(click_freq, click_duration)
                            time.sleep(0.05)
                        time.sleep(0.15)
                        last_distance = distance_num
                    
                    # Main sonar tone - intensity affects volume by varying frequency sweep
                    if intensity_multiplier > 0.7:
                        # High intensity: add harmonics
                        winsound.Beep(base_freq, beep_duration)
                        time.sleep(beep_duration / 1000.0 * 0.2)
                        winsound.Beep(int(base_freq * 1.2), int(beep_duration * 0.6))
                    else:
                        # Normal: single tone
                        winsound.Beep(base_freq, beep_duration)
                    
                    # Frequency sweep for strong signals - intensity affects sweep range
                    if signal >= 70:
                        sweep_range = int(frequency * (0.1 + intensity_multiplier * 0.3))
                        time.sleep(beep_duration / 1000.0 * 0.3)
                        winsound.Beep(sweep_freq, int(beep_duration * 0.5))
                    
                    time.sleep(gap_duration / 1000.0)
                    
                    # Update status with intensity info
                    distance = data.get('distance', '~?')
                    intensity_pct = int(self.wave_intensity * 100)
                    status_text = f"📊 {signal}% | {distance} | {base_freq}Hz | ⚡{intensity_pct}%"
                    self.audio_status.config(text=status_text, foreground="#00ff00")
                    
                else:
                    self.audio_playing = False
                    break
            except Exception as e:
                print(f"Audio error: {e}")
                time.sleep(0.1)
    
    def draw_matrix_rain(self):
        """Draw true Matrix-style organic flowing data - chaotic dense waves"""
        try:
            canvas = self.matrix_canvas
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            
            if w < 100 or h < 20:
                return  # Canvas not ready yet, skip drawing
            
            canvas.delete("matrix")
            
            self.matrix_counter += 1
            
            # Generate fresh data pool more frequently for variety
            if self.matrix_counter % 10 == 0:
                self.matrix_data_pool = self.generate_matrix_text()
            
            # Update falling characters
            new_chars = []
            for char_data in self.matrix_chars:
                char_data['y'] += char_data['speed']
                
                # Keep if visible
                if char_data['y'] < h + 20:
                    new_chars.append(char_data)
            
            self.matrix_chars = new_chars
            
            # Spawn new characters VERY frequently for DENSE Matrix look
            if len(self.matrix_chars) < 120 and self.matrix_data_pool and w > 50:
                import random
                # Spawn 2-3 chars per frame for true dense effect
                spawn_count = random.randint(2, 3) if len(self.matrix_chars) < 100 else 1
                for _ in range(spawn_count):
                    new_char = {
                        'x': random.randint(0, max(w - 20, 10)),  # Safe bounds
                        'y': random.randint(-100, -20),  # Start well above top
                        'text': random.choice(self.matrix_data_pool),
                        'speed': random.choice([0.3, 0.4, 0.5, 0.7, 0.9, 1.1, 1.3, 1.5]),  # Discrete speed tiers
                        'color': random.choice(['#00ff00'] * 5 + ['#00ff88', '#00aa00', '#008800']),  # Heavy green bias
                        'opacity_start': random.uniform(0.7, 1.0)
                    }
                    self.matrix_chars.append(new_char)
            
            # DRAW MATRIX TEXT - Authentic cascading effect with strong glow
            for char_data in self.matrix_chars:
                # Fade based on life cycle
                fade_range = h * 1.2
                fade_progress = (char_data['y'] / fade_range)
                
                if fade_progress < 0.08:
                    opacity = fade_progress * 12.5  # Quick fade in
                elif fade_progress > 0.82:
                    opacity = (1.0 - fade_progress) * 5.56  # Quick fade out
                else:
                    opacity = 1.0
                
                opacity = max(0, min(1.0, opacity))
                
                if opacity > 0.08:
                    # Triple-layer glow for authentic Matrix effect
                    # Dark shadow (far glow)
                    canvas.create_text(
                        char_data['x'] + 2, char_data['y'] + 2,
                        text=char_data['text'],
                        fill="#001a00",
                        font=("Courier New", 7),
                        anchor="nw",
                        tag="matrix"
                    )
                    # Mid glow (close shadow)
                    if opacity > 0.3:
                        canvas.create_text(
                            char_data['x'] + 1, char_data['y'] + 1,
                            text=char_data['text'],
                            fill="#003300",
                            font=("Courier New", 8),
                            anchor="nw",
                            tag="matrix"
                        )
                    
                    # Main bright text
                    canvas.create_text(
                        char_data['x'], char_data['y'],
                        text=char_data['text'],
                        fill=char_data['color'],
                        font=("Courier New", 10, "bold"),
                        anchor="nw",
                        tag="matrix"
                    )
        
        except Exception as e:
            pass
    
    def generate_matrix_text(self):
        """Generate diverse data for true Matrix effect - lots of variety"""
        import random
        data = []
        
        # Base network data
        networks_list = list(self.networks.values())[:15]
        
        if not networks_list:
            networks_list = []
        
        # Massive variety of content
        
        # Network info
        for net in networks_list:
            ssid = net.get('ssid', 'NET')[:12]
            signal = net.get('signal', 0)
            encryption = net.get('encryption', '?')[0:3]
            bssid = net.get('bssid', '00:00:00:00:00:00')
            
            data.extend([
                ssid,
                f"{signal}%",
                encryption,
                bssid[-8:],
                ">>",
                "<<",
            ])
        
        # ASCII-like Matrix characters
        matrix_chars = ['█', '▓', '░', '║', '═', '╔', '╗', '╚', '╝', '▄', '▀', 
                       '0', '1', '◆', '●', '○', '◇', '◈', '▪', '▫', '■', '□']
        data.extend(matrix_chars * 3)
        
        # Cyberpunk keywords
        keywords = ['NEXUS', 'BREACH', 'ALERT', 'SYSTEM', 'NETWORK', 'THREAT', 
                   'SCAN', 'ACCESS', 'CODE', 'DATA', 'FLOW', 'STREAM', 'SIGNAL',
                   'ONLINE', 'ACTIVE', 'ENABLED', 'DETECTED', 'ANALYZING', 'STATUS',
                   'CONNECT', 'SYNC', 'LOAD', 'INIT', 'EXECUTE', 'TRACE', 'NODE',
                   'PACKET', 'ROUTER', 'DEVICE', 'SSID', 'BSSID', 'FREQ', 'CHANNEL']
        data.extend(keywords)
        
        # Hex-like codes
        hex_digits = ['0x', '7F', 'A0', 'FF', '80', '40', 'C0', 'E0', '01', '02']
        data.extend(hex_digits * 2)
        
        # Symbols and visual separators
        symbols = ['>>>', '<<<', '---', '===', '***', '...', '|||', '###', '%%%', '@@@']
        data.extend(symbols)
        
        # Short binary-like sequences
        data.extend(['01010', '11001', '10110', '00111', '10101', '11111', '00000'])
        
        return data if data else ['MATRIX', 'DATA', 'FLOW', 'NETWORK', 'SIGNAL']

if __name__ == "__main__":
    root = tk.Tk()
    app = WiFiScanner(root)
    root.mainloop()
