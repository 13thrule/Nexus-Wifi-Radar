#!/usr/bin/env python3
"""
⚡ NEXUS CYBERDECK - UNIFIED PRODUCTION/DEMO EDITION ⚡
Raspberry Pi Optimized - Full Features (40+ features)
Works on both Raspberry Pi hardware and Windows
Auto-detects hardware and switches between real WiFi or mock data
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import threading
import time
import math
import re
from datetime import datetime
from collections import defaultdict
import os
import random
import signal
import sys

# Raspberry Pi specific imports (graceful fallback)
try:
    import RPi.GPIO as GPIO
    RPI_GPIO = True
except (ImportError, RuntimeError):
    RPI_GPIO = False
    print("⚠️  GPIO not available (not on Raspberry Pi hardware)")

try:
    import iwlib
    RPI_IWLIB = True
except ImportError:
    RPI_IWLIB = False
    print("⚠️  iwlib not available, using iwlist fallback")

# Audio support - try Pi first, then fallback to Windows
try:
    from pydub import AudioSegment
    from pydub.playback import play
    AUDIO_PYDUB = True
except ImportError:
    AUDIO_PYDUB = False

try:
    import winsound
    AUDIO_WINSOUND = True
except ImportError:
    AUDIO_WINSOUND = False

# Detect platform
IS_RASPBERRY_PI = RPI_GPIO or (os.path.exists('/proc/cpuinfo') and 'ARM' in open('/proc/cpuinfo').read() if os.path.exists('/proc/cpuinfo') else False)

class WiFiScannerRPi:
    """NEXUS WiFi Scanner - Unified Production Edition (Pi + Windows Compatible)"""
    
    # Mock WiFi networks for testing - with realistic distance variations
    MOCK_NETWORKS = {
        "AA:BB:CC:DD:EE:01": {"ssid": "HomeNetwork-5G", "signal": 95, "channel": 36, "security": "WPA3", "speed": "867Mbps", "distance": "~5ft"},
        "AA:BB:CC:DD:EE:02": {"ssid": "Neighbor WiFi", "signal": 65, "channel": 11, "security": "WPA2", "speed": "150Mbps", "distance": "~50ft"},
        "AA:BB:CC:DD:EE:03": {"ssid": "Guest Network", "signal": 35, "channel": 6, "security": "WPA2-PSK", "speed": "72Mbps", "distance": "~150ft"},
        "AA:BB:CC:DD:EE:04": {"ssid": "Hidden Network", "signal": 78, "channel": 1, "security": "WPA3", "speed": "433Mbps", "distance": "~25ft"},
        "AA:BB:CC:DD:EE:05": {"ssid": "OpenWiFi", "signal": 22, "channel": 44, "security": "Open", "speed": "N/A", "distance": "~250ft"},
        "AA:BB:CC:DD:EE:06": {"ssid": "CoffeeShop", "signal": 48, "channel": 9, "security": "WPA2", "speed": "54Mbps", "distance": "~100ft"},
        "AA:BB:CC:DD:EE:07": {"ssid": "School-Net", "signal": 55, "channel": 48, "security": "WPA2-Enterprise", "speed": "300Mbps", "distance": "~75ft"},
        "AA:BB:CC:DD:EE:08": {"ssid": "Work VPN", "signal": 88, "channel": 149, "security": "WPA3", "speed": "1200Mbps", "distance": "~15ft"},
        "AA:BB:CC:DD:EE:09": {"ssid": "IoT Devices", "signal": 28, "channel": 6, "security": "WEP", "speed": "11Mbps", "distance": "~200ft"},
        "AA:BB:CC:DD:EE:10": {"ssid": "Mesh Node", "signal": 72, "channel": 36, "security": "WPA2", "speed": "300Mbps", "distance": "~40ft"},
    }
    
    def __init__(self, root):
        self.root = root
        self.root.title("⚡ NEXUS RPi - UNIFIED EDITION ⚡")
        
        # Detect if running on Pi hardware
        self.is_rpi = IS_RASPBERRY_PI
        self.use_mock_data = not self.is_rpi  # Use mock on non-Pi, real on Pi
        
        # Detect screen and optimize window
        if self.is_rpi:
            # Full screen on actual Pi
            self.screen_width = root.winfo_screenwidth()
            self.screen_height = root.winfo_screenheight()
            self.root.attributes('-fullscreen', True)
        else:
            # Windowed on Windows/test
            self.screen_width = 1280
            self.screen_height = 800
        
        self.root.geometry(f"{self.screen_width}x{self.screen_height}")
        self.root.configure(bg="#000000")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Core scanning variables
        self.networks = {}
        self.is_scanning = False
        self.scan_thread = None
        self.packet_count = 0
        self.update_interval = 50  # 20 FPS
        self.rotation_angle = 0
        self.signal_history = defaultdict(list)
        self.network_positions = {}
        
        # Cyberdeck features
        self.event_log = []
        self.max_log_events = 100
        self.threat_level = 0
        self.threat_counter = 0
        self.critical_networks_count = 0
        self.last_event_log_count = 0
        
        # Audio/Hydrophone settings
        self.audio_playing = False
        self.audio_muted = False
        self.audio_thread = None
        
        # Animation timers
        self.scan_spinner = 0
        self.color_cycle = 0
        
        # Matrix rain effect
        self.matrix_chars = []
        self.matrix_counter = 0
        self.matrix_data_pool = []
        
        # UI themes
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
        }
        
        self.theme = self.ui_themes[self.current_profile]
        self.setup_ui()
        
        # Log system info
        mode = "🍓 REAL HARDWARE" if self.is_rpi else "💻 TEST MODE (Mock Data)"
        self.log_event("SYSTEM", f"✅ NEXUS Cyberdeck initialized - {mode}")
        self.log_event("INFO", "📋 Full-featured with all 40+ features")
        self.log_event("INFO", f"🎨 Available themes: 4 | 📡 Max display networks: 16")
        
        self.schedule_update()
        
        # Register shutdown handlers
        signal.signal(signal.SIGINT, self.on_shutdown)
        signal.signal(signal.SIGTERM, self.on_shutdown)
    
    def setup_ui(self):
        """Setup the complete UI"""
        main_frame = tk.Frame(self.root, bg=self.theme["bg_main"])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header = tk.Label(
            main_frame,
            text="⚡ NEXUS WiFi Scanner - Unified Edition ⚡",
            font=("Courier", 14, "bold"),
            fg=self.theme["text_primary"],
            bg=self.theme["bg_main"],
            pady=10
        )
        header.pack(fill=tk.X)
        
        # Control panel
        self.setup_controls(main_frame)
        
        # Matrix data rain canvas (visual effect between controls and tabs)
        self.matrix_canvas = tk.Canvas(self.root, bg="#000000", height=150, highlightthickness=0)
        self.matrix_canvas.pack(fill="both", padx=3, pady=(0, 3))
        
        # Notebook with tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.create_scan_tab()
        self.create_radar_tab()
        self.create_threats_tab()
        self.create_stats_tab()
        self.create_events_tab()
        
        # Status bar
        self.setup_statusbar(main_frame)
    
    def play_network_sonar(self):
        """Play sonar-like audio for networks based on signal strength"""
        if self.audio_muted:
            return
        
        try:
            while self.audio_playing and self.networks:
                # Play a tone for each network
                for bssid, data in list(self.networks.items())[:10]:
                    if not self.audio_playing:
                        break
                    
                    signal = data['signal']
                    security = data.get('security', '').upper()
                    
                    # Map signal strength to frequency
                    frequency = int(400 + (signal / 100) * 1600)
                    frequency = max(37, min(32767, frequency))  # Clamp to valid range
                    
                    # Adjust duration based on security
                    if 'WEP' in security or 'OPEN' in security:
                        duration = 100
                    elif 'WPA3' in security:
                        duration = 200
                    else:
                        duration = 150
                    
                    # Play the tone - try winsound first (Windows), then ALSA on Pi
                    if AUDIO_WINSOUND:
                        try:
                            import winsound
                            winsound.Beep(frequency, duration)
                        except Exception as e:
                            pass
                    elif self.is_rpi:
                        # ALSA beep on Pi
                        try:
                            os.system(f"speaker-test -t sine -f {frequency} -l 1 > /dev/null 2>&1 &")
                        except:
                            pass
                    
                    time.sleep(0.05)
        except Exception as e:
            print(f"Audio error: {e}")
    
    def draw_hydrophone_visualizer(self):
        """Draw audio frequency visualizer as horizontal bars"""
        if not hasattr(self, 'visualizer_canvas'):
            return
        
        canvas = self.visualizer_canvas
        w = canvas.winfo_width()
        h = canvas.winfo_height()
        
        if w < 2 or h < 2:
            return
        
        canvas.delete("all")
        canvas.create_rectangle(0, 0, w, h, fill=self.theme["bg_panel"], outline=self.theme["border_color"])
        
        # Generate 5 frequency bars
        bar_width = (w - 6) // 5
        bar_height = h - 4
        
        # Simulate audio frequencies with varying heights
        frequencies = [
            int(bar_height * (0.3 + 0.2 * abs(math.sin(self.color_cycle / 30)))),
            int(bar_height * (0.5 + 0.2 * abs(math.sin(self.color_cycle / 25)))),
            int(bar_height * (0.7 + 0.2 * abs(math.sin(self.color_cycle / 20)))),
            int(bar_height * (0.5 + 0.2 * abs(math.sin(self.color_cycle / 35)))),
            int(bar_height * (0.4 + 0.2 * abs(math.sin(self.color_cycle / 28))))
        ]
        
        # Draw bars
        for i, freq_height in enumerate(frequencies):
            x = 3 + i * (bar_width + 1)
            y_top = h - 2 - freq_height
            
            # Color based on height
            if freq_height > bar_height * 0.7:
                color = "#ff0000"
            elif freq_height > bar_height * 0.4:
                color = "#ffff00"
            else:
                color = "#00ff00"
            
            canvas.create_rectangle(x, y_top, x + bar_width, h - 2,
                                   fill=color, outline=self.theme["text_accent"], width=1)
    
    def setup_controls(self, parent):
        """Setup control buttons and sliders"""
        ctrl_frame = tk.Frame(parent, bg=self.theme["bg_panel"], height=60)
        ctrl_frame.pack(fill=tk.X, padx=5, pady=5)
        ctrl_frame.pack_propagate(False)
        
        # Start/Stop buttons
        btn_frame = tk.Frame(ctrl_frame, bg=self.theme["bg_panel"])
        btn_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.btn_start = tk.Button(
            btn_frame, text="🔍 START SCAN", command=self.start_scan,
            bg=self.theme["button_primary"], fg="#000000",
            font=("Courier", 10, "bold"), relief=tk.FLAT, height=2
        )
        self.btn_start.pack(side=tk.LEFT, padx=2, fill=tk.BOTH, expand=True)
        
        self.btn_stop = tk.Button(
            btn_frame, text="⏹️ STOP", command=self.stop_scan,
            bg=self.theme["text_secondary"], fg="#000000",
            font=("Courier", 10, "bold"), relief=tk.FLAT, state=tk.DISABLED, height=2
        )
        self.btn_stop.pack(side=tk.LEFT, padx=2, fill=tk.BOTH, expand=True)
        
        # Theme buttons
        theme_frame = tk.Frame(ctrl_frame, bg=self.theme["bg_panel"])
        theme_frame.pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            theme_frame, text="🟢", command=lambda: self.apply_theme("neon_green"),
            bg="#00ff00", fg="#000000", font=("Courier", 9, "bold"), width=3, height=2
        ).pack(side=tk.LEFT, padx=1)
        
        tk.Button(
            theme_frame, text="🔵", command=lambda: self.apply_theme("neon_cyan"),
            bg="#00ffff", fg="#000000", font=("Courier", 9, "bold"), width=3, height=2
        ).pack(side=tk.LEFT, padx=1)
        
        tk.Button(
            theme_frame, text="🟣", command=lambda: self.apply_theme("neon_purple"),
            bg="#ff00ff", fg="#000000", font=("Courier", 9, "bold"), width=3, height=2
        ).pack(side=tk.LEFT, padx=1)
        
        tk.Button(
            theme_frame, text="🔴", command=lambda: self.apply_theme("neon_red"),
            bg="#ff0000", fg="#000000", font=("Courier", 9, "bold"), width=3, height=2
        ).pack(side=tk.LEFT, padx=1)
        
        # Hydrophone visualizer
        hydro_label = tk.Label(ctrl_frame, text="🔊 HYDROPHONE:", 
                              font=("Courier", 9, "bold"), fg="#00ff88",
                              bg=self.theme["bg_panel"])
        hydro_label.pack(side=tk.RIGHT, padx=5)
        
        self.visualizer_canvas = tk.Canvas(ctrl_frame, bg=self.theme["bg_panel"], 
                                           width=120, height=35, highlightthickness=1,
                                           highlightbackground=self.theme["border_color"])
        self.visualizer_canvas.pack(side=tk.RIGHT, padx=3)
        
        # Audio control button
        self.btn_audio = tk.Button(
            ctrl_frame, text="🔊 AUDIO ON", command=self.toggle_hydrophone_audio,
            bg="#00ff88", fg="#000000", font=("Courier", 8, "bold"),
            relief=tk.RAISED, height=2, width=10
        )
        self.btn_audio.pack(side=tk.RIGHT, padx=2)
    
    def create_scan_tab(self):
        """Scan results tab"""
        tab = tk.Frame(self.notebook, bg=self.theme["bg_panel"])
        self.notebook.add(tab, text="📡 SCAN", padding=5)
        
        # Networks list
        list_frame = tk.Frame(tab, bg=self.theme["bg_panel"])
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("SSID", "BSSID", "SIGNAL", "CHANNEL", "SECURITY", "SPEED")
        self.networks_tree = ttk.Treeview(list_frame, columns=columns, height=15, show="tree headings")
        
        style = ttk.Style()
        style.configure("Treeview", font=("Courier", 8), rowheight=20)
        style.configure("Treeview.Heading", font=("Courier", 9, "bold"))
        
        widths = [120, 120, 50, 60, 100, 60]
        for col, width in zip(columns, widths):
            self.networks_tree.column(col, width=width)
            self.networks_tree.heading(col, text=col)
        
        self.networks_tree.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.networks_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.networks_tree.configure(yscrollcommand=scrollbar.set)
    
    def create_radar_tab(self):
        """Animated radar tab"""
        tab = tk.Frame(self.notebook, bg=self.theme["radar_bg"])
        self.notebook.add(tab, text="🎯 RADAR", padding=5)
        
        self.radar_canvas = tk.Canvas(
            tab, width=500, height=500,
            bg=self.theme["radar_bg"], highlightthickness=0
        )
        self.radar_canvas.pack(fill=tk.BOTH, expand=True, pady=10)
        
        info_frame = tk.Frame(tab, bg=self.theme["bg_panel"])
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.radar_info = tk.Label(
            info_frame,
            text="Networks: 0 | Threat: SAFE | Status: Ready",
            font=("Courier", 9),
            fg=self.theme["text_primary"],
            bg=self.theme["bg_panel"]
        )
        self.radar_info.pack(anchor=tk.W)
    
    def create_threats_tab(self):
        """Threat analysis tab"""
        tab = tk.Frame(self.notebook, bg=self.theme["bg_panel"])
        self.notebook.add(tab, text="⚠️ THREATS", padding=5)
        
        # Threat level indicator
        indicator_frame = tk.Frame(tab, bg=self.theme["bg_panel"])
        indicator_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.threat_label = tk.Label(
            indicator_frame,
            text="🟢 THREAT LEVEL: SAFE",
            font=("Courier", 12, "bold"),
            fg="#00ff00",
            bg=self.theme["bg_panel"]
        )
        self.threat_label.pack()
        
        # Threats text
        threats_frame = tk.Frame(tab, bg=self.theme["bg_panel"])
        threats_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.threats_text = scrolledtext.ScrolledText(
            threats_frame,
            font=("Courier", 9),
            bg="#000000",
            fg=self.theme["text_primary"],
            height=15,
            wrap=tk.WORD
        )
        self.threats_text.pack(fill=tk.BOTH, expand=True)
    
    def create_stats_tab(self):
        """Statistics tab"""
        tab = tk.Frame(self.notebook, bg=self.theme["bg_panel"])
        self.notebook.add(tab, text="📊 STATS", padding=5)
        
        self.stats_text = scrolledtext.ScrolledText(
            tab,
            font=("Courier", 9),
            bg="#000000",
            fg=self.theme["text_secondary"],
            height=18,
            wrap=tk.WORD
        )
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_events_tab(self):
        """Event log tab"""
        tab = tk.Frame(self.notebook, bg=self.theme["bg_panel"])
        self.notebook.add(tab, text="📋 EVENTS", padding=5)
        
        self.event_display = tk.Text(
            tab,
            font=("Courier", 8),
            bg="#000000",
            fg=self.theme["text_primary"],
            height=20,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.event_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Configure tags for different event types
        self.event_display.tag_config("header", foreground=self.theme["text_accent"])
        self.event_display.tag_config("info", foreground=self.theme["text_primary"])
        self.event_display.tag_config("warning", foreground="#ffff00")
        self.event_display.tag_config("critical", foreground="#ff0000")
    
    def setup_statusbar(self, parent):
        """Status bar"""
        status_frame = tk.Frame(parent, bg=self.theme["border_color"], height=25)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_frame,
            text="Ready | Packets: 0",
            font=("Courier", 8),
            fg="#000000",
            bg=self.theme["border_color"],
            padx=10
        )
        self.status_label.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    def get_wifi_interface(self):
        """Auto-detect WiFi interface name"""
        try:
            for iface in ['wlan0', 'wlan1', 'wlp3s0', 'wlp4s0']:
                result = subprocess.run(['ip', 'link', 'show', iface],
                                      capture_output=True, timeout=2)
                if result.returncode == 0:
                    return iface
        except:
            pass
        return 'wlan0'
    
    def scan_wifi_real(self):
        """Scan actual WiFi networks using iwlist or nmcli (for Raspberry Pi)"""
        try:
            iface = self.get_wifi_interface()
            
            # Try iwlist first
            try:
                output = subprocess.run(['sudo', 'iwlist', iface, 'scan'],
                                      capture_output=True, text=True, timeout=10)
                if output.returncode == 0:
                    return self.parse_iwlist_output(output.stdout)
            except:
                pass
            
            # Fallback to nmcli
            try:
                output = subprocess.run(['nmcli', 'dev', 'wifi', 'list'],
                                      capture_output=True, text=True, timeout=10)
                if output.returncode == 0:
                    return self.parse_nmcli_output(output.stdout)
            except:
                pass
            
            return {}
        except Exception as e:
            print(f"WiFi scan failed: {e}")
            return {}
    
    def parse_iwlist_output(self, output):
        """Parse iwlist scan output into network dict"""
        networks = {}
        
        for line in output.split('\n'):
            if 'SSID:' in line:
                ssid = line.split('SSID:"')[1].split('"')[0] if 'SSID:"' in line else "Hidden"
            elif 'Cell' in line and 'Address:' in line:
                bssid = line.split('Address: ')[1].strip()
            elif 'Signal level' in line:
                dbm = int(line.split('=')[1].split()[0])
                signal = max(0, min(100, (dbm + 100) * 2))
                networks[bssid] = {
                    "ssid": ssid,
                    "signal": signal,
                    "channel": "?",
                    "security": "Unknown",
                    "speed": "?"
                }
        
        return networks
    
    def parse_nmcli_output(self, output):
        """Parse nmcli device wifi list output into network dict"""
        networks = {}
        lines = output.strip().split('\n')[1:]
        
        for line in lines:
            parts = line.split()
            if len(parts) >= 5:
                ssid = parts[0]
                bssid = parts[1]
                signal = int(parts[2])
                security = ' '.join(parts[4:])
                
                networks[bssid] = {
                    "ssid": ssid,
                    "signal": signal,
                    "channel": "?",
                    "security": security,
                    "speed": "?"
                }
        
        return networks
    
    def simulate_scan(self):
        """Simulate WiFi scanning with mock data and realistic variations"""
        for bssid, info in self.MOCK_NETWORKS.items():
            if bssid not in self.networks:
                self.networks[bssid] = info.copy()
            else:
                variation = random.randint(-2, 2)
                current_signal = self.networks[bssid]['signal']
                new_signal = max(0, min(100, current_signal + variation))
                self.networks[bssid]['signal'] = new_signal
        
        self.packet_count += 1
        self.update_networks_display()
    
    def update_networks_display(self):
        """Update the networks treeview"""
        for item in self.networks_tree.get_children():
            self.networks_tree.delete(item)
        
        sorted_nets = sorted(self.networks.items(), key=lambda x: x[1].get("signal", 0), reverse=True)
        
        for bssid, info in sorted_nets:
            signal = info.get('signal', 0)
            self.networks_tree.insert(
                "",
                "end",
                values=(
                    info.get("ssid", "Hidden")[:20],
                    bssid,
                    f"{signal}%",
                    info.get("channel", "?"),
                    info.get("security", "Unknown"),
                    info.get("speed", "?")
                )
            )
    
    def start_scan(self):
        """Start continuous scanning"""
        if self.is_scanning:
            return
        
        self.is_scanning = True
        self.packet_count = 0
        self.btn_start.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        self.status_label.config(text="[SCANNING] Processing WiFi networks...", fg="#ffff00")
        self.networks.clear()
        
        if self.use_mock_data:
            self.log_event("SCAN", "🔍 Scan started (MOCK DATA)")
        else:
            self.log_event("SCAN", "🔍 Scan started (REAL HARDWARE)")
        
        # Start audio automatically
        if not self.audio_playing:
            self.audio_playing = True
            self.btn_audio.config(text="🔇 AUDIO OFF", bg="#ff0000")
            self.audio_thread = threading.Thread(target=self.play_network_sonar, daemon=True)
            self.audio_thread.start()
            self.log_event("SYSTEM", "🔊 Hydrophone enabled")
        
        def scan():
            while self.is_scanning:
                if self.use_mock_data:
                    self.simulate_scan()
                else:
                    self.networks.update(self.scan_wifi_real())
                    self.update_networks_display()
                
                time.sleep(2)
        
        self.scan_thread = threading.Thread(target=scan, daemon=True)
        self.scan_thread.start()
    
    def stop_scan(self):
        """Stop scanning"""
        self.is_scanning = False
        self.audio_playing = False
        self.btn_start.config(state=tk.NORMAL)
        self.btn_stop.config(state=tk.DISABLED)
        self.btn_audio.config(text="🔊 AUDIO ON", bg="#00ff88")
        self.status_label.config(text="Ready | Scan stopped", fg=self.theme["text_primary"])
        self.log_event("SCAN", "⏹️ Scan stopped by user")
    
    def apply_theme(self, theme_name):
        """Apply a color theme"""
        if theme_name in self.ui_themes:
            self.current_profile = theme_name
            self.theme = self.ui_themes[theme_name]
            self.root.configure(bg=self.theme["bg_main"])
            self.log_event("PROFILE", f"🎨 Theme: {self.ui_themes[theme_name]['name']}")
    
    def toggle_hydrophone_audio(self):
        """Toggle hydrophone audio playback"""
        if not self.networks:
            self.log_event("WARNING", "No networks to scan - start scan first")
            return
        
        if self.audio_playing:
            self.audio_playing = False
            self.btn_audio.config(text="🔊 AUDIO ON", bg="#00ff88")
            self.log_event("SYSTEM", "🔇 Hydrophone audio disabled")
        else:
            self.audio_playing = True
            self.btn_audio.config(text="🔇 AUDIO OFF", bg="#ff0000")
            self.audio_thread = threading.Thread(target=self.play_network_sonar, daemon=True)
            self.audio_thread.start()
            self.log_event("SYSTEM", "🔊 Hydrophone audio enabled")
    
    def analyze_encryption_security(self, auth_string):
        """Analyze encryption and return risk details"""
        auth_lower = auth_string.lower() if auth_string else ""
        
        if 'open' in auth_lower or 'none' in auth_lower or not auth_string:
            return ("🔴 CRITICAL", "No Authentication", ["No encryption", "Anyone can connect", "All traffic in plaintext"])
        
        if 'wep' in auth_lower:
            return ("🔴 CRITICAL", "WEP (Broken)", ["WEP is completely broken", "Can be cracked in minutes", "Deprecated since 2003"])
        
        if 'wpa3' in auth_lower:
            return ("🟢 SECURE", "WPA3 (Latest)", ["Latest WiFi security", "Protection against brute-force", "Strong password cracking defense"])
        
        if 'wpa2' in auth_lower:
            if 'enterprise' in auth_lower:
                return ("🟢 SECURE", "WPA2-Enterprise (EAP)", ["Certificate-based authentication", "Highest security for enterprise", "802.1X authentication"])
            else:
                return ("🟢 GOOD", "WPA2-Personal", ["Strong encryption (AES-CCMP)", "Secure if good password", "Industry standard"])
        
        if 'wpa' in auth_lower:
            return ("🟡 MEDIUM", "WPA-Personal", ["Vulnerable to brute force", "Password strength important", "32+ char password recommended"])
        
        return ("🟡 UNKNOWN", auth_string, ["Security type unclear", "Verify network details"])
    
    def update_threat_display(self):
        """Update threat analysis with vulnerability details"""
        self.threats_text.config(state=tk.NORMAL)
        self.threats_text.delete("1.0", tk.END)
        
        if not self.networks:
            self.threats_text.insert("end", "⏳ Scanning for networks...\nPress START SCAN to begin", "warning")
            self.threats_text.config(state=tk.DISABLED)
            return
        
        critical_count = 0
        good_count = 0
        threat_text = "═" * 70 + "\n"
        threat_text += "🛡️  VULNERABILITY ANALYSIS\n"
        threat_text += "═" * 70 + "\n\n"
        
        critical_nets = []
        good_nets = []
        
        for bssid, data in self.networks.items():
            risk, desc, vulns = self.analyze_encryption_security(data.get('security', ''))
            if 'CRITICAL' in risk:
                critical_nets.append((bssid, data, risk, desc, vulns))
                critical_count += 1
            else:
                good_nets.append((bssid, data, risk, desc, vulns))
                good_count += 1
        
        if critical_nets:
            threat_text += "🔴 CRITICAL VULNERABILITIES\n"
            threat_text += "─" * 70 + "\n"
            for bssid, data, risk, desc, vulns in critical_nets:
                ssid = data.get('ssid', bssid)
                threat_text += f"\n{ssid}\n"
                threat_text += f"  BSSID: {bssid}\n"
                threat_text += f"  Signal: {data['signal']}% | Channel: {data.get('channel', '?')}\n"
                threat_text += f"  Security: {desc}\n"
                threat_text += f"  Vulnerabilities:\n"
                for vuln in vulns:
                    threat_text += f"    • {vuln}\n"
            threat_text += "\n"
        
        if good_nets:
            threat_text += "🟢 SECURE NETWORKS\n"
            threat_text += "─" * 70 + "\n"
            for bssid, data, risk, desc, vulns in good_nets:
                ssid = data.get('ssid', bssid)
                threat_text += f"\n{ssid}\n"
                threat_text += f"  BSSID: {bssid}\n"
                threat_text += f"  Signal: {data['signal']}% | Security: {desc}\n"
        
        threat_text += "\n" + "═" * 70 + "\n"
        threat_text += f"Summary: {critical_count} CRITICAL | {good_count} SECURE\n"
        
        self.threats_text.insert("end", threat_text)
        self.threats_text.config(state=tk.DISABLED)
        
        if critical_count > 0:
            self.threat_level = 2
            self.threat_label.config(text=f"🔴 THREAT LEVEL: CRITICAL ({critical_count} VULNERABLE)")
        else:
            self.threat_level = 0
            self.threat_label.config(text="🟢 THREAT LEVEL: SAFE")
    
    def update_stats_display(self):
        """Update comprehensive statistics display"""
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete("1.0", tk.END)
        
        if not self.networks:
            self.stats_text.insert("end", "⏳ Scanning for networks...\nPress START SCAN to begin")
            self.stats_text.config(state=tk.DISABLED)
            return
        
        avg_signal = sum(d['signal'] for d in self.networks.values()) / len(self.networks)
        max_signal = max(d['signal'] for d in self.networks.values())
        min_signal = min(d['signal'] for d in self.networks.values())
        
        enc_count = {"WEP": 0, "WPA": 0, "WPA2": 0, "WPA3": 0, "Open": 0}
        signal_bands = {"Excellent (80-100%)": 0, "Good (60-79%)": 0, "Fair (40-59%)": 0, "Weak (<40%)": 0}
        channel_dist = {}
        
        for data in self.networks.values():
            auth = data.get('security', '').upper()
            sig = data['signal']
            ch = data.get('channel', 0)
            
            if 'WEP' in auth:
                enc_count["WEP"] += 1
            elif 'WPA3' in auth:
                enc_count["WPA3"] += 1
            elif 'WPA2' in auth:
                enc_count["WPA2"] += 1
            elif 'WPA' in auth:
                enc_count["WPA"] += 1
            elif 'OPEN' in auth or 'NONE' in auth:
                enc_count["Open"] += 1
            
            if sig >= 80:
                signal_bands["Excellent (80-100%)"] += 1
            elif sig >= 60:
                signal_bands["Good (60-79%)"] += 1
            elif sig >= 40:
                signal_bands["Fair (40-59%)"] += 1
            else:
                signal_bands["Weak (<40%)"] += 1
            
            ch_key = f"Channel {ch}"
            channel_dist[ch_key] = channel_dist.get(ch_key, 0) + 1
        
        stats = f"""╔═══════════════════════════════════════════════════════════╗
║            📊 NETWORK STATISTICS ANALYSIS 📊            ║
╚═══════════════════════════════════════════════════════════╝

🌐 OVERALL SUMMARY
─────────────────────────────────────────────────────────────
Total Networks:       {len(self.networks)}
Average Signal:       {avg_signal:.1f}%
Strongest Signal:     {max_signal}%
Weakest Signal:       {min_signal}%
Total Scans:          {self.packet_count}

🔐 ENCRYPTION BREAKDOWN
─────────────────────────────────────────────────────────────"""
        
        for enc_type, count in enc_count.items():
            if count > 0:
                percent = (count / len(self.networks) * 100)
                if enc_type == "WEP" or enc_type == "Open":
                    icon = "🔴"
                elif enc_type == "WPA3":
                    icon = "🟢"
                elif enc_type == "WPA2":
                    icon = "🟡"
                else:
                    icon = "⚪"
                
                bar = "█" * int(percent / 5) + "░" * (20 - int(percent / 5))
                stats += f"\n{icon} {enc_type:8} │ {bar} {count:2} ({percent:5.1f}%)"
        
        stats += f"""

📡 SIGNAL STRENGTH DISTRIBUTION
─────────────────────────────────────────────────────────────"""
        
        for band, count in signal_bands.items():
            if count > 0:
                percent = (count / len(self.networks) * 100)
                bar = "█" * int(percent / 5) + "░" * (20 - int(percent / 5))
                stats += f"\n{band:20} │ {bar} {count:2} ({percent:5.1f}%)"
        
        stats += f"""

📶 CHANNEL DISTRIBUTION (Top 10)
─────────────────────────────────────────────────────────────"""
        
        sorted_channels = sorted(channel_dist.items(), key=lambda x: x[1], reverse=True)[:10]
        for ch, count in sorted_channels:
            stats += f"\n{ch:15} │ {count:2} networks"
        
        stats += f"""

═══════════════════════════════════════════════════════════
"""
        
        self.stats_text.insert("end", stats)
        self.stats_text.config(state=tk.DISABLED)
    
    def draw_radar(self):
        """Draw animated cyberpunk radar with proper network positioning"""
        self.radar_canvas.delete("all")
        
        w = self.radar_canvas.winfo_width()
        h = self.radar_canvas.winfo_height()
        
        if w < 2: w = 500
        if h < 2: h = 500
        
        # Draw background grid pattern
        grid_spacing = 40
        for x in range(0, w, grid_spacing):
            self.radar_canvas.create_line(x, 0, x, h, fill=self.theme["grid_color"], width=1)
        for y in range(0, h, grid_spacing):
            self.radar_canvas.create_line(0, y, w, y, fill=self.theme["grid_color"], width=1)
        
        cx, cy = w // 2, h // 2
        r = (min(w, h) // 2 - 50)
        
        self.rotation_angle = (self.rotation_angle + 5) % 360
        
        # Draw distance rings with measurements
        distance_values = [50, 100, 150, 200]
        for dist_ft in distance_values:
            radius = r * (dist_ft / 200.0)
            self.radar_canvas.create_oval(cx - radius, cy - radius,
                                         cx + radius, cy + radius,
                                         outline=self.theme["text_secondary"], width=2)
            label_text = f"[{dist_ft}ft]"
            self.radar_canvas.create_text(cx + radius - 20, cy - 15, text=label_text,
                                         fill=self.theme["text_secondary"], font=("Courier New", 8, "bold"))
        
        # Draw crosshairs
        crosshair_size = 20
        self.radar_canvas.create_line(cx - crosshair_size, cy, cx + crosshair_size, cy,
                                     fill=self.theme["text_primary"], width=2)
        self.radar_canvas.create_line(cx, cy - crosshair_size, cx, cy + crosshair_size,
                                     fill=self.theme["text_primary"], width=2)
        
        # Draw center point
        self.radar_canvas.create_oval(cx - 8, cy - 8, cx + 8, cy + 8,
                                     fill=self.theme["text_primary"], outline=self.theme["text_primary"], width=3)
        self.radar_canvas.create_text(cx, cy + 20, text="[YOU]", fill=self.theme["text_primary"],
                                     font=("Courier New", 9, "bold"))
        
        # Draw rotating scan line
        angle_rad = self.rotation_angle * 3.14159 / 180
        end_x = cx + r * math.cos(angle_rad)
        end_y = cy + r * math.sin(angle_rad)
        self.radar_canvas.create_line(cx, cy, end_x, end_y, fill=self.theme["text_primary"], width=3)
        self.radar_canvas.create_line(cx, cy, end_x, end_y, fill=self.theme["text_accent"], width=1)
        
        # Draw networks
        for i, (bssid, data) in enumerate(list(self.networks.items())[:16]):
            sig = data['signal']
            signal_normalized = max(0, min(1.0, sig / 100.0))
            radius = r * signal_normalized
            
            angle = (hash(bssid) % 360) * 3.14159 / 180
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            
            security = data.get('security', '').upper()
            if 'WPA3' in security:
                color = "#00ff00"
            elif 'WPA2' in security:
                color = self.theme["button_primary"]
            elif 'WEP' in security or 'OPEN' in security:
                color = "#ff0000"
            else:
                color = "#ffff00"
            
            self.radar_canvas.create_oval(
                x - 6, y - 6, x + 6, y + 6,
                fill=color, outline=self.theme["text_accent"], width=2
            )
            
            display_ssid = data.get('ssid', bssid)[:12]
            self.radar_canvas.create_text(x + 12, y, text=display_ssid,
                                         fill=color, font=("Courier New", 8))
        
        self.radar_info.config(
            text=f"Networks: {len(self.networks)} | Threat: {['SAFE', 'WARNING', 'CRITICAL'][self.threat_level]} | Status: {'🔴 SCANNING' if self.is_scanning else '🟢 READY'}"
        )
    
    def log_event(self, event_type, message):
        """Log an event"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.event_log.append((timestamp, event_type, message))
        
        if len(self.event_log) > self.max_log_events:
            self.event_log.pop(0)
        
        self.update_event_log_display()
    
    def update_event_log_display(self):
        """Update event display"""
        if not hasattr(self, 'event_display'):
            return
        
        if len(self.event_log) == self.last_event_log_count:
            return
        
        self.last_event_log_count = len(self.event_log)
        
        self.event_display.config(state=tk.NORMAL)
        self.event_display.delete("1.0", tk.END)
        
        for timestamp, event_type, message in self.event_log[-30:]:
            tag = "info"
            if event_type in ("CRITICAL", "ERROR"):
                tag = "critical"
            elif event_type == "WARNING":
                tag = "warning"
            elif event_type in ("SCAN", "PROFILE", "SYSTEM", "INFO", "TEST"):
                tag = "header"
            
            line = f"[{timestamp}] {event_type:10} > {message}\n"
            self.event_display.insert(tk.END, line, tag)
        
        self.event_display.see(tk.END)
        self.event_display.config(state=tk.DISABLED)
    
    def schedule_update(self):
        """Schedule animation updates"""
        self.update_animations()
        self.root.after(self.update_interval, self.schedule_update)
    
    def update_animations(self):
        """Update all animations"""
        self.rotation_angle = (self.rotation_angle + 2) % 360
        self.scan_spinner = (self.scan_spinner + 1) % 360
        self.color_cycle = (self.color_cycle + 1) % 300
        
        # Update displays
        self.draw_radar()
        self.draw_matrix_rain()
        self.draw_hydrophone_visualizer()
        self.update_threat_display()
        self.update_stats_display()
        
        if self.is_scanning:
            self.status_label.config(
                text=f"[SCANNING] Packets: {self.packet_count} | Networks: {len(self.networks)}",
                fg="#ffff00"
            )
    
    def on_close(self):
        """Close handler"""
        if self.is_scanning:
            self.stop_scan()
        
        if messagebox.askyesno("Quit", "Exit NEXUS Cyberdeck?"):
            self.root.destroy()

    def generate_matrix_text(self):
        """Generate Matrix-style data text"""
        data_points = [
            "NEXUS", "SCAN_ACTIVE", "SIGNAL_STRONG", "ENCRYPTED", "THREAT_LEVEL_0",
            "NETWORK_ID", "FREQ_2400MHZ", "CHANNEL_6", "RSN_INFO", "WPA2_AES",
            "BSSID_SCAN", "POWER_LEVEL", "WIRELESS_ACTIVE", "CRYPTO_ENABLED",
            "MAC_ADDRESS", "SSID_BROADCAST", "BEACON_INTERVAL", "DHCP_ENABLED",
            "FIREWALL_ACTIVE", "INTRUSION_DETECT", "PACKET_CAPTURE", "DATA_FLOW",
            "13thrule", "//13thrule", "[13thrule]", "13thrule_ACTIVE", "13THRULE",
            "13thrule_SCAN", "13thrule_MODE", "CYBERDECK", "//13thrule_ONLINE"
        ]
        return data_points
    
    def draw_matrix_rain(self):
        """Draw Matrix-style cascading data effect"""
        try:
            canvas = self.matrix_canvas
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            
            if w < 100 or h < 20:
                return
            
            canvas.delete("matrix")
            
            self.matrix_counter += 1
            
            # Generate fresh data pool
            if self.matrix_counter % 10 == 0:
                self.matrix_data_pool = self.generate_matrix_text()
            
            # Update falling characters
            new_chars = []
            for char_data in self.matrix_chars:
                char_data['y'] += char_data['speed']
                
                if char_data['y'] < h + 20:
                    new_chars.append(char_data)
            
            self.matrix_chars = new_chars
            
            # Spawn new characters frequently
            if len(self.matrix_chars) < 80 and self.matrix_data_pool and w > 50:
                spawn_count = random.randint(1, 2) if len(self.matrix_chars) < 60 else 0
                for _ in range(spawn_count):
                    new_char = {
                        'x': random.randint(0, max(w - 50, 10)),
                        'y': random.randint(-50, -10),
                        'text': random.choice(self.matrix_data_pool),
                        'speed': random.choice([0.3, 0.5, 0.7, 0.9, 1.1, 1.3]),
                        'color': random.choice(['#00ff00'] * 5 + ['#00ff88', '#00aa00'])
                    }
                    self.matrix_chars.append(new_char)
            
            # Draw matrix characters with glow
            for char_data in self.matrix_chars:
                fade_range = h * 1.2
                fade_progress = (char_data['y'] / fade_range)
                
                if fade_progress < 0.1:
                    opacity = fade_progress * 10
                elif fade_progress > 0.8:
                    opacity = (1.0 - fade_progress) * 5
                else:
                    opacity = 1.0
                
                opacity = max(0, min(1.0, opacity))
                
                if opacity > 0.1:
                    # Glow effect
                    canvas.create_text(
                        char_data['x'] + 1, char_data['y'] + 1,
                        text=char_data['text'],
                        fill="#003300",
                        font=("Courier New", 7),
                        anchor="nw",
                        tag="matrix"
                    )
                    # Main text
                    canvas.create_text(
                        char_data['x'], char_data['y'],
                        text=char_data['text'],
                        fill=char_data['color'],
                        font=("Courier New", 8, "bold"),
                        anchor="nw",
                        tag="matrix"
                    )
        except:
            pass
    
    def on_shutdown(self, signum, frame):
        """Handle graceful shutdown"""
        print("\n🛑 Shutting down NEXUS Cyberdeck...")
        self.is_scanning = False
        self.audio_playing = False
        
        if RPI_GPIO:
            GPIO.cleanup()
        
        self.root.quit()
        sys.exit(0)

def main():
    root = tk.Tk()
    app = WiFiScannerRPi(root)
    root.mainloop()

if __name__ == "__main__":
    main()
