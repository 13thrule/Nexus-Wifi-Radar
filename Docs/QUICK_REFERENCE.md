# ⚡ NEXUS CYBERDECK - QUICK REFERENCE

## File Structure
```
RaspberryPi-Edition/
├── gui_scanner_rpi_DEMO.py          ← Test version (Windows compatible)
├── gui_scanner_rpi_PROD.py          ← Production version (Real Pi hardware)
├── build_cyberdeck_os.sh            ← Custom OS builder script
├── setup_cyberdeck.sh               ← Automated Pi setup script
├── nexus-scanner.service            ← Systemd service file
├── CYBERDECK_FULL_GUIDE.md          ← Complete installation guide
└── README.txt                       ← Project info
```

## Installation Quick Start

### On Raspberry Pi (copy files first):
```bash
# Copy files to Pi
scp -r RaspberryPi-Edition/* pi@raspberrypi.local:~/

# SSH into Pi
ssh pi@raspberrypi.local

# Run setup
bash setup_cyberdeck.sh

# Auto-starts after reboot
sudo reboot
```

### On Windows (for testing):
```bash
# Run the test version
cd RaspberryPi-Edition
python gui_scanner_rpi_DEMO.py
```

## Audio Fix Summary

**Problem**: `winsound.Beep()` failing silently  
**Root Cause**: Invalid frequency range (must be 37-32767 Hz)  
**Solution**:
- Clamped frequency: `frequency = max(37, min(32767, frequency))`
- Added error handling with try/except
- Added debug output

**Current Status**: ✅ Audio should now work

## Cyberdeck Build Components

### 1. Operating System Layer
- **File**: `build_cyberdeck_os.sh`
- **Purpose**: Creates custom Raspberry Pi OS image
- **Features**:
  - Bookworm Lite base
  - Pre-installed scanner
  - Custom systemd services
  - Optimized kernel parameters
  - Minimal bloatware

### 2. Application Layer
- **Demo**: `gui_scanner_rpi_DEMO.py` (Windows testing)
- **Production**: `gui_scanner_rpi_PROD.py` (Real hardware)
- **Features**:
  - Real WiFi scanning (iwlist/iw)
  - Threat vulnerability detection
  - Audio sonar (variable frequency)
  - Radar visualization
  - Event logging
  - 4 color themes
  - Full-screen mode

### 3. System Integration
- **Service**: `nexus-scanner.service`
- **Purpose**: Systemd unit file
- **Features**:
  - Auto-start on boot
  - Resource limiting (512MB RAM, 80% CPU)
  - Automatic restart on crash
  - Integrated logging (journalctl)

### 4. Setup Automation
- **Script**: `setup_cyberdeck.sh`
- **Purpose**: Automated Raspberry Pi configuration
- **Features**:
  - Dependency installation
  - Service setup
  - WiFi scanning permissions
  - Audio configuration
  - Display environment setup
  - Auto-boot configuration

## Key Technologies

### WiFi Scanning
- **Windows/Test**: Mock data generator
- **Production**: Real scanning with `iwlist wlan0 scan`
- **Parsing**: Regex extraction of SSID, BSSID, signal strength
- **Frequency**: All bands (2.4GHz & 5GHz supported)

### Audio System
- **Primary**: `winsound.Beep()` (Windows/Pi)
- **Fallback**: PyDub + PyAudio (advanced, optional)
- **Mapping**: Signal strength (0-100%) → Frequency (400-2000 Hz)
- **Duration**: Based on security level (100-200ms)

### Display Modes
- **Test**: Tkinter GUI (resizable window)
- **Production**: Full-screen X11 (DISPLAY=:0)
- **Themes**: 4 color schemes (Green/Cyan/Purple/Red)
- **Animations**: Matrix rain, radar scan line, frequency bars

## System Architecture

```
┌─────────────────────────────────────────┐
│     NEXUS Cyberdeck (Raspberry Pi)      │
├─────────────────────────────────────────┤
│  Boot: systemd → nexus-scanner service  │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │  Scanner Application             │  │
│  ├──────────────────────────────────┤  │
│  │ • WiFi Scanning (iwlist)         │  │
│  │ • Threat Detection               │  │
│  │ • Audio Sonar (winsound)         │  │
│  │ • Radar Display                  │  │
│  │ • Event Logging                  │  │
│  │ • Statistics & Analysis          │  │
│  │ • 4 Color Themes                 │  │
│  └──────────────────────────────────┘  │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │  System Services                 │  │
│  ├──────────────────────────────────┤  │
│  │ • NetworkManager (WiFi)          │  │
│  │ • ALSA (Audio)                   │  │
│  │ • SSH (Remote)                   │  │
│  │ • Logging (journald)             │  │
│  └──────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

## Keyboard Controls

### Scanning
```
[SPACE/ENTER]  - Start/Stop scan
[S]            - Pause/Resume scan
[R]            - Reset scanner
[Q]            - Cycle themes (4 options)
[A]            - Toggle audio sonar
[T]            - Show threats tab
[L]            - Show logs tab
```

### UI
```
[ESC]          - Toggle fullscreen
[Tab]          - Next tab
[Shift+Tab]    - Previous tab
[Ctrl+C]       - Emergency shutdown
```

## Signal Strength Scale

```
100% ═══════════════════════════════ Excellent (5-10 ft)
 90% ═══════════════════════════════ Very Good (10-25 ft)
 70% ═════════════════════════════  Good (25-50 ft)
 50% ════════════════════════════   Fair (50-100 ft)
 30% ══════════════════════════     Weak (100-200 ft)
 10% ════════════════════════       Critical (200+ ft)
  0% ════════════════════════       No Signal
```

## Threat Levels

```
🔴 CRITICAL    Open or WEP - Vulnerable to attack
🟡 UNKNOWN     WPA2/PSK - Requires verification
🟢 SECURE      WPA3 - Modern encryption
```

## Performance Tips

### Optimize on Pi
1. Disable Bluetooth: `sudo systemctl disable bluetooth`
2. Reduce scan interval in code (edit `SCAN_INTERVAL`)
3. Disable animations if sluggish
4. Use passive scanning only (no packet injection)
5. Monitor temps: `vcgencmd measure_temp`

### Monitor System
```bash
# View service logs
journalctl -u nexus-scanner -f

# Check system resources
top
htop
free -h

# Monitor WiFi
iwconfig wlan0
iw dev wlan0 link
```

## Troubleshooting

### Audio Not Working
```bash
# Test audio system
speaker-test -t sine -f 1000 -l 1

# Check ALSA
alsamixer
amixer sset Master unmute

# Check service logs
journalctl -u nexus-scanner | grep -i audio
```

### WiFi Not Scanning
```bash
# Check WiFi interface
ip link show
iwconfig

# Test manual scan
sudo iwlist wlan0 scan

# Check permissions
sudo usermod -a -G netdev pi
```

### Service Not Starting
```bash
# Check status
sudo systemctl status nexus-scanner

# View error logs
journalctl -u nexus-scanner -n 50

# Manual start with debug
python3 /opt/nexus_scanner.py
```

## Configuration Files

### Service Config
- Location: `/etc/systemd/system/nexus-scanner.service`
- Edit: `sudo systemctl edit nexus-scanner`
- Reload: `sudo systemctl daemon-reload`

### Scanner Settings
- Location: `/opt/nexus_scanner.py`
- Edit: `sudo nano /opt/nexus_scanner.py`
- Restart: `sudo systemctl restart nexus-scanner`

### System Logs
- Location: `/var/log/nexus/`
- View: `journalctl -u nexus-scanner`
- Export: `journalctl -u nexus-scanner --no-pager > log.txt`

## Default Credentials

```
Username: pi
Password: cyberdeck (CHANGE THIS!)
Hostname: nexus-cyberdeck (or raspberrypi)
```

## Important Notes

- ⚠️ **Passive Scanning Only** - No packet injection or deauthentication
- ⚠️ **Get Permission** - Always scan only networks you own or have permission for
- ⚠️ **Change Password** - Run `passwd` immediately after first boot
- ⚠️ **Enable SSH Key Auth** - Don't rely on password-only SSH
- ⚠️ **Respect Privacy** - Don't use for unauthorized network analysis

## Support & Resources

- **Full Guide**: `CYBERDECK_FULL_GUIDE.md`
- **Source Code**: `gui_scanner_rpi_PROD.py`
- **Setup Script**: `setup_cyberdeck.sh`
- **OS Builder**: `build_cyberdeck_os.sh`
- **Service File**: `nexus-scanner.service`

---

**Version**: 1.0 PRODUCTION  
**Target**: Raspberry Pi 4/5 (Bookworm 64-bit)  
**Updated**: December 25, 2025
