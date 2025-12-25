# 🖥️ NEXUS CYBERDECK - COMPLETE BUILD GUIDE

## Overview
Transform a Raspberry Pi 4/5 into a full-featured WiFi security analyzer with a cyberpunk aesthetic. The NEXUS Cyberdeck is a standalone device for network reconnaissance, threat detection, and security analysis.

## System Architecture

```
┌─────────────────────────────────────────────────────┐
│         NEXUS CYBERDECK OS (Bookworm Lite)          │
├─────────────────────────────────────────────────────┤
│  Boot Loader (u-boot) → Kernel → systemd            │
├─────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────┐   │
│  │ NEXUS Scanner Service (systemd)              │   │
│  │ ├─ WiFi Scanning (iwlist/iw)                │   │
│  │ ├─ Threat Detection                         │   │
│  │ ├─ Event Logging                            │   │
│  │ ├─ Audio Sonar                              │   │
│  │ └─ Radar Animation                          │   │
│  └──────────────────────────────────────────────┘   │
│                                                       │
│  ┌──────────────────────────────────────────────┐   │
│  │ Display System (X11 / Wayland)               │   │
│  │ ├─ Minimal Desktop Environment              │   │
│  │ ├─ Custom Wallpaper & Theme                 │   │
│  │ └─ Full-screen Scanner GUI                  │   │
│  └──────────────────────────────────────────────┘   │
│                                                       │
│  ┌──────────────────────────────────────────────┐   │
│  │ System Services                              │   │
│  │ ├─ NetworkManager (WiFi config)             │   │
│  │ ├─ ALSA (Audio)                             │   │
│  │ ├─ SSH (Remote access)                      │   │
│  │ └─ Systemd-journald (Logging)               │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

## Hardware Requirements

### Recommended
- **Raspberry Pi 4 Model B** (8GB RAM minimum, 2GB acceptable)
- **Raspberry Pi 5** (preferred - better performance)

### Display Options
- **7" Official Pi Touchscreen** (supports touch input)
- **10" portable monitor** (HDMI)
- **Laptop screen adapter** (generic 15-17" HDMI)
- **Car display** (12V HDMI monitor)

### Accessories
- **microSD card**: 32GB+ Class 10 (Samsung EVO+ recommended)
- **Power supply**: 5V 3A USB-C (official Pi charger recommended)
- **Networking**: Built-in WiFi (supports 2.4GHz & 5GHz)
- **GPIO**: Optional - LED indicators, buttons for hardware control
- **Audio**: 3.5mm jack or USB speakers (for sonar output)
- **Case**: 3D printed cyberdeck case (design files included)

## Installation Guide

### Step 1: Prepare Installation Media

**On your computer (Windows/Linux/Mac):**

1. Download NEXUS Cyberdeck OS image (or build it):
```bash
# If building from source:
cd RaspberryPi-Edition
bash build_cyberdeck_os.sh
# Output: nexus_cyberdeck.img
```

2. Flash to microSD card:
```bash
# Windows - Use Raspberry Pi Imager or Balena Etcher
# Select Image: nexus_cyberdeck.img
# Select Drive: Your microSD card
# Click Write

# Linux/Mac:
sudo dd if=nexus_cyberdeck.img of=/dev/sdX bs=4M status=progress
sudo sync
```

### Step 2: Hardware Setup

```
┌──────────────────┐
│  Power Supply    │
│  (5V 3A USB-C)   │
└────────┬─────────┘
         │
    ┌────▼────┐
    │   RPi   │◄──── GPIO Header (optional LED/buttons)
    │  4 or 5 │
    └────┬─────┘
         │
    ┌────▼────────────┐
    │    Display      │
    │ (HDMI or Touch) │
    └─────────────────┘
```

1. Insert microSD card into Pi
2. Connect power supply (don't turn on yet)
3. Connect display (HDMI or touchscreen)
4. Optional: Connect speakers for audio sonar
5. Optional: Connect keyboard/mouse or use touchscreen
6. Power on the Pi

### Step 3: First Boot

System will automatically:
1. ✓ Expand filesystem to fill SD card
2. ✓ Configure WiFi
3. ✓ Initialize system services
4. ✓ Launch NEXUS Scanner (fullscreen)
5. ✓ Start network scanning

### Step 4: Initial Configuration

**Default Credentials:**
- Username: `pi`
- Password: `cyberdeck` (change on first login!)

**Connect via SSH (optional):**
```bash
ssh pi@nexus-cyberdeck.local
# or
ssh pi@raspberrypi.local  # if hostname not changed
```

## Operating the Cyberdeck

### Scanner Controls

**Keyboard Shortcuts:**
```
[SPACE] or [ENTER]    - Start/Stop scanning
[A]                   - Toggle audio sonar
[Q]                   - Cycle themes (Green/Cyan/Purple/Red)
[T]                   - Show threat analysis
[S]                   - Show statistics
[R]                   - Reset scanner state
[ESC]                 - Toggle fullscreen
[CTRL+C]              - Emergency shutdown
```

**On-Screen Controls:**
- 🔍 **SCAN** - Start/stop WiFi scanning
- 🔊 **AUDIO** - Enable/disable sonar beeps
- 🎨 **THEME** - Cycle color themes
- 📊 **STATS** - View network statistics
- 🔴 **THREATS** - View vulnerability analysis

### Tabs in Scanner

1. **SCAN** - Real-time network detection with signal strength
2. **RADAR** - Visual representation of network positions (distance by signal strength)
3. **THREATS** - Vulnerability assessment and security analysis
4. **STATS** - Detailed statistics and encryption breakdown
5. **EVENTS** - Comprehensive event log with timestamps

### Understanding the Display

**Network Entry Format:**
```
[95%] HomeNetwork-5G      | WPA3       | AA:BB:CC:DD:EE:01
└─┬──┘ └────┬──────────┘  └────┬────┘  └───────┬────────┘
  │        SSID               Security        BSSID (MAC)
Signal %-based
on dBm
```

**Signal Strength Mapping:**
- 🟢 90-100%: Excellent (nearby, strong signal)
- 🟢 70-90%: Good (close, usable)
- 🟡 50-70%: Fair (medium distance)
- 🟡 30-50%: Weak (far, unreliable)
- 🔴 <30%: Critical (very far, interference)

**Threat Levels:**
- 🔴 **CRITICAL**: Open or WEP security - vulnerable
- 🟡 **UNKNOWN**: WPA2/WPA2-PSK - needs verification
- 🟢 **SECURE**: WPA3 - modern encryption

## Advanced Configuration

### Remote SSH Access

```bash
# From your computer:
ssh pi@<IP_ADDRESS>

# Enable SSH at boot:
sudo systemctl enable ssh
sudo systemctl start ssh

# Change password:
passwd
```

### Customize Scanner Settings

Edit the scanner configuration:
```bash
sudo nano /opt/nexus_scanner.py
# Or edit /usr/local/lib/nexus_config.json
```

### Monitor WiFi Scanning Service

```bash
# View service status:
sudo systemctl status nexus-scanner

# View live logs:
sudo journalctl -u nexus-scanner -f

# Restart service:
sudo systemctl restart nexus-scanner

# Stop scanner:
sudo systemctl stop nexus-scanner

# Start at custom time:
sudo systemctl start nexus-scanner
```

### GPIO LED Indicators (Optional Hardware Hack)

Wire LEDs to GPIO pins for visual feedback:

```python
# In /opt/nexus_scanner.py (after GPIO init):
GPIO.setup(17, GPIO.OUT)  # Scanning status
GPIO.setup(27, GPIO.OUT)  # Threat detected
GPIO.setup(22, GPIO.OUT)  # Audio active

# Use with:
GPIO.output(17, GPIO.HIGH)   # Scanning active
GPIO.output(27, GPIO.HIGH)   # Threat found
GPIO.output(22, GPIO.HIGH)   # Audio on
```

### Change Hostname

```bash
sudo raspi-config
# Select: System Options > Hostname > Enter new name
# Reboot to apply
```

### Update System

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install --only-upgrade python3 python3-tk
```

## Troubleshooting

### Scanner Won't Start
```bash
# Check service status:
sudo systemctl status nexus-scanner

# Restart:
sudo systemctl restart nexus-scanner

# View errors:
sudo journalctl -u nexus-scanner | tail -20
```

### No WiFi Networks Detected
```bash
# Check WiFi adapter:
iwconfig
ip link show

# Rescan networks:
sudo iwlist wlan0 scan

# Restart WiFi:
sudo systemctl restart networking
```

### Audio Not Working
```bash
# Test audio:
aplay -l
speaker-test -t sine -f 1000 -l 1

# Check ALSA config:
alsamixer

# Unmute if needed:
amixer sset Master unmute
amixer sset Master 100%
```

### Performance Issues
```bash
# Check CPU temperature:
vcgencmd measure_temp

# View resource usage:
top
htop

# Reduce visual effects in scanner:
# Edit settings, disable animations
```

### Can't Connect via SSH
```bash
# Check IP address:
hostname -I

# Or find on network:
nmap -p 22 192.168.1.0/24

# Enable SSH if disabled:
sudo systemctl enable ssh
sudo systemctl start ssh
```

## Security Best Practices

1. **Change Default Password**
   ```bash
   passwd
   ```

2. **Disable SSH if not needed**
   ```bash
   sudo systemctl disable ssh
   sudo systemctl stop ssh
   ```

3. **Update System Regularly**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

4. **Restrict Sudo Access**
   ```bash
   sudo visudo
   # Limit who can use sudo
   ```

5. **Use Strong WiFi Credentials**
   - Change RPi WiFi password if sharing network
   - Use WPA3 when possible

## Performance Optimization

### Reduce Boot Time
```bash
# Disable unnecessary services:
sudo systemctl disable bluetooth
sudo systemctl disable cups
sudo systemctl disable avahi-daemon
```

### Improve WiFi Scanning Speed
```bash
# Reduce scan timeout in config:
# /opt/nexus_scanner.py
SCAN_TIMEOUT = 5  # seconds (default 10)
SCAN_INTERVAL = 1  # seconds (default 2)
```

### Memory Optimization
```bash
# Monitor RAM usage:
free -h

# Clear cache if needed:
sync; echo 3 > /proc/sys/vm/drop_caches
```

## Network Scanning Ethics & Legality

⚠️ **IMPORTANT**: The NEXUS Cyberdeck performs passive WiFi scanning only.

**Legal Use Cases:**
- ✓ Scanning your own networks
- ✓ Security auditing (with permission)
- ✓ Network troubleshooting
- ✓ Penetration testing (authorized)

**Prohibited Uses:**
- ✗ Scanning networks without permission
- ✗ Unauthorized security testing
- ✗ Violating local privacy laws
- ✗ Wiretapping or eavesdropping

Always obtain written authorization before scanning networks you don't own.

## Customization Ideas

### Themes
- Add more color schemes in `set_theme()`
- Create animated color cycling
- Load themes from config file

### Hardware Integration
- Add GPIO button for manual scan trigger
- LED indicators for network status
- Temperature sensor display
- Battery status indicator (for portable use)

### Extended Features
- Packet capture and analysis
- Geographic location tracking
- Network history and trends
- Automated threat reporting
- Integration with SIEM systems

### Case Design
- 3D printed cyberpunk case files
- Wall-mounted installation
- Portable briefcase setup
- Vehicle-mounted dashboard

## Support & Resources

- **Documentation**: `CYBERDECK_INSTALL.md` (this file)
- **Source Code**: `gui_scanner_rpi_DEMO.py` (test version)
- **Source Code**: `gui_scanner_rpi_PROD.py` (production version)
- **Build Script**: `build_cyberdeck_os.sh` (OS builder)

## Warranty & Disclaimer

⚖️ **NEXUS Cyberdeck is provided "AS IS"**

- Use at your own risk
- No warranty for hardware damage
- Authors not responsible for misuse
- Comply with all local laws and regulations
- Obtain proper authorization for network testing

---

**Created**: December 2025  
**Version**: 1.0 PRODUCTION  
**Target**: Raspberry Pi 4/5  
**Compatibility**: Bookworm 64-bit Lite OS
