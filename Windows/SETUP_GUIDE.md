# 🎮 NEXUS WiFi Radar - Windows Setup Guide

Welcome to NEXUS on Windows! Get up and scanning in minutes.

## 📋 Quick Overview

**System Requirements:**
- Windows 10 or later
- Python 3.8+ (comes with Tkinter)
- USB WiFi adapter (optional - uses Windows native WiFi API)

## ⚡ Quick Start (2 minutes)

### Step 1️⃣: Install Python
1. Download [Python 3.10+](https://www.python.org/downloads/) from python.org
2. **Important**: Check "Add Python to PATH" during install
3. Verify installation:
```cmd
python --version
```

### Step 2️⃣: Install Dependencies
```cmd
pip install pillow
```

### Step 3️⃣: Run NEXUS
```cmd
cd "path\to\NEXUS-WiFi-Radar\Windows"
python nexus-wifi-radar.py
```

That's it! 🎉 The app uses Windows built-in WiFi scanning.

## 📚 Features

| Feature | Windows | Raspberry Pi |
|---------|---------|--------------|
| Network Scanning | ✅ Windows API | ✅ Linux (iwlist/nmcli) |
| Visual Themes | ✅ 4 themes | ✅ 4 themes |
| Audio Sonar | ✅ Beeper | ✅ Beeper |
| Radar Display | ✅ Full | ✅ Full |
| Matrix Rain | ✅ With "13thrule" | ✅ With "13thrule" |
| Auto-Launch | ❌ Manual | ✅ Systemd service |
| GUI Tabs | ✅ 5 tabs | ✅ 5 tabs |

## 🎨 Themes Available

Press **T** to cycle through themes:
- 🟢 **NEON GREEN** - Classic cyberpunk (default)
- 🔵 **NEON CYAN** - Cool blue tones
- 🟣 **NEON PURPLE** - Violet cyberpunk
- 🔴 **NEON RED** - Danger mode red

## 🎮 Controls

| Key | Action |
|-----|--------|
| **SPACE** | Start/Stop WiFi scan |
| **T** | Cycle color themes |
| **M** | Mute/Unmute audio |
| **1-5** | Switch tabs |
| **Mouse Wheel** | Zoom radar |
| **Click Network** | Play audio signature |
| **Q** or Close | Exit |

## 🔊 Audio System

The app plays unique audio signatures for each network:
- **Frequency** = Signal strength (higher = stronger signal)
- **Duration** = Network stability
- **Beep patterns** = Security type

Mute with **M** key if it gets loud!

## 🧪 Troubleshooting

### "No networks found"
- Windows WiFi adapter must be enabled
- Check: Settings → Network → WiFi (toggle on/off)
- Try running as Administrator

### Python not found
- Didn't check "Add Python to PATH" during install
- Solution: Reinstall Python, check the PATH option
- Or use: `python.exe nexus-wifi-radar.py` (full path)

### "ModuleNotFoundError: No module named 'PIL'"
- Run: `pip install pillow`

### App freezes during scan
- Network scan is normal (5-10 seconds)
- First launch is slower
- Check if antivirus is blocking netsh

### No audio output
- Ensure system volume is not muted
- Check: Settings → Sound → Volume mixer
- Try different output device

## 📱 WiFi Adapter

### Windows Native WiFi (Recommended)
- Uses built-in Windows WiFi API (no external tools needed)
- Works with any WiFi adapter Windows recognizes
- No adapter-specific software required

### USB WiFi Adapter (Advanced)
- Not required - Windows API covers all networks
- Optional for advanced WiFi scanning
- Popular adapters: TP-Link, Alfa, Netgear, MediaTek

## 🔧 Advanced Options

### Run as Administrator (Bypass restrictions)
```cmd
# Right-click Command Prompt → Run as Administrator
python nexus-wifi-radar.py
```

### Run without audio
```cmd
# Edit line 16 in nexus-wifi-radar.py:
winsound = None  # Disable winsound import
```

### Change window size
Edit line 27:
```python
self.root.geometry("1920x1080")  # Larger resolution
```

## 📂 File Structure

```
Windows/
├── nexus-wifi-radar.py     → Main application
├── SETUP_GUIDE.md          → This file
└── README.txt              → Quick reference
```

## 🎯 Command Line Options

The Windows version doesn't have CLI flags, but you can modify:

**In the `__init__` method (~line 25):**
```python
# Change theme at startup
self.current_profile = "neon_cyan"  # Instead of "neon_green"

# Disable effects for weak computers
self.effects_enabled = False

# Increase animation speed
self.effects_speed = 2.0  # Double speed
```

## 💾 Saving Network Data

Networks are displayed in the app, but also:
- CSV export: Use Export button in Stats tab
- View in Excel/Google Sheets for analysis
- Compare scans over time

## 🔐 Privacy & Security

- **No internet required** - Works completely offline
- **No telemetry** - Doesn't send data anywhere
- **Network data shown**: SSID, Signal strength, Security type
- **Cannot decrypt WPA passwords** - For analysis only

## 🌐 Network Analysis

The app shows:
- **SSID** - Network name
- **BSSID** - Physical MAC address
- **Channel** - WiFi frequency channel
- **Signal** - Strength in dBm
- **Security** - WPA2, WPA3, Open, etc.
- **Threat Level** - Based on security analysis

## 📊 Tabs Explained

1. **Scan** - Live network scanning and radar display
2. **Stats** - Network statistics and charts
3. **Matrix** - Cyberpunk Matrix rain effect (Easter egg!)
4. **Event Log** - Security events and analysis
5. **Settings** - Theme, audio, effects control

## 🎬 Performance Tips

For older computers:
```python
# In __init__, reduce animation:
self.update_interval = 100    # Lower FPS (10 FPS instead of 20)
self.effects_speed = 0.5      # Slower animations
self.effects_enabled = False  # Disable fancy effects
```

## 🆚 Windows vs Raspberry Pi

| Aspect | Windows | Pi |
|--------|---------|-----|
| Setup time | 2 min | 5 min |
| Dependencies | 1 pip package | Multiple |
| Auto-launch | Manual | Automatic (systemd) |
| Performance | Excellent | Good |
| Portability | Desktop | Portable/Cyberdeck |
| WiFi scanning | Windows API | iwlist/nmcli |

## ✅ Verification Checklist

- [ ] Python 3.8+ installed and in PATH
- [ ] Pillow installed (`pip install pillow`)
- [ ] WiFi adapter enabled in Windows Settings
- [ ] App launches without errors
- [ ] Networks appear in scan (within 10 seconds)
- [ ] Audio beeping when clicking networks
- [ ] Theme cycling works (press T)
- [ ] Radar display animates smoothly

**All checked? 🎉 Start scanning!**

---

**Running into issues?** Check the console output for error messages. Most problems are Python path or missing Pillow.
