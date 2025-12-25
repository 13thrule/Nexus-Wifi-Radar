# 🚀 NEXUS WiFi Radar - Raspberry Pi Setup Guide

Welcome! This guide walks you through setting up NEXUS on your Raspberry Pi in **3 simple steps**.

## 📋 Quick Overview

```
1-Setup/      → Install dependencies (Python, libraries)
2-Config/     → Configure system (WiFi, display, audio)
3-SystemD/    → Enable auto-launch on boot
4-Utils/      → Testing tools (audio, WiFi calibration)
```

## ⚡ Quick Start (5 minutes)

### Step 1️⃣: Installation
```bash
cd ~/NEXUS-WiFi-Radar/Raspberry-Pi
bash 1-Setup/install.sh
```
**What it does**: Updates system, installs Python3, pip, Tkinter, and required libraries

### Step 2️⃣: Configuration
```bash
bash 2-Config/configure.sh
```
**What it does**: Enables WiFi, optimizes display, sets permissions

### Step 3️⃣: Auto-Launch Setup
```bash
bash 3-SystemD/setup-service.sh
```
**What it does**: Registers NEXUS to start automatically on Pi boot

## ▶️ Running NEXUS

### First Time (Manual Launch)
```bash
python3 nexus-wifi-radar-pi.py
```

### After Auto-Launch Setup
The app will start automatically when you power on the Pi. Access via:
- **Local Display**: Appears on HDMI screen
- **SSH Remote**: `ssh pi@raspberrypi.local`

## 🧪 Testing

### Test Audio System
```bash
bash 4-Utils/test-audio.sh
```
Verifies speakers and beeper are working

### Calibrate WiFi
```bash
python3 4-Utils/wifi_calibrate.py
```
Fine-tunes WiFi signal detection for your environment

### Monitor System
```bash
python3 4-Utils/system_monitor.py
```
Shows real-time CPU/memory/network stats

## 🎯 All-in-One Setup (Single Command)

Want everything at once?
```bash
bash install-nexus.sh
```
This runs all 3 steps automatically. Equivalent to running Steps 1→2→3 above.

## ⚠️ Troubleshooting

### "Command not found: python3"
- Run Step 1 again: `bash 1-Setup/install.sh`

### "No wireless interface found"
- Check USB WiFi adapter is plugged in
- Try: `iwconfig` or `ip link show`
- See HARDWARE_SETUP.md for adapter compatibility

### "No audio output"
- Run: `bash 4-Utils/test-audio.sh`
- Check ALSA mixer: `alsamixer`
- Ensure speakers connected to 3.5mm jack

### App won't start automatically
- Verify setup completed: `sudo systemctl status nexus-scanner`
- Check logs: `journalctl -u nexus-scanner -n 20`
- Re-run Step 3: `bash 3-SystemD/setup-service.sh`

## 📁 File Structure

```
Raspberry-Pi/
├── 1-Setup/
│   ├── install.sh          → Dependency installer
│   └── requirements.txt     → Python packages
├── 2-Config/
│   └── configure.sh         → System configuration
├── 3-SystemD/
│   └── setup-service.sh     → Auto-launch setup
├── 4-Utils/
│   ├── test-audio.sh        → Audio verification
│   ├── wifi_calibrate.py    → Signal calibration
│   ├── system_monitor.py    → Resource monitor
│   └── auto_launch.sh       → Legacy auto-start
├── nexus-wifi-radar-pi.py   → Main application
├── install-nexus.sh         → Master installer
├── QUICKSTART.md            → 3-minute overview
├── SETUP_GUIDE.md           → This file (detailed)
└── requirements.txt         → Python dependencies
```

## 🔧 Manual Step Reference

**DON'T use this unless you know what you're doing:**

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install dependencies
sudo apt-get install -y python3 python3-pip python3-tk wireless-tools

# Install Python packages
pip3 install -r requirements.txt

# Enable WiFi
sudo rfkill unblock wlan

# Register auto-launch
sudo cp 3-SystemD/nexus-scanner.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable nexus-scanner.service
sudo systemctl start nexus-scanner.service
```

## 💡 Tips

- **First launch is slow**: App scans for WiFi networks on startup (10-20 sec)
- **WiFi scanning**: Requires root privileges on most Linux distributions
- **Display resolution**: Set in `raspi-config` if 7" touch screen isn't scaling properly
- **Remote access**: SSH to `pi@raspberrypi.local` to run app headless

## 📚 More Info

- [QUICK_REFERENCE.md](../Docs/QUICK_REFERENCE.md) - Feature guide
- [HARDWARE_SETUP.md](../Docs/HARDWARE_SETUP.md) - WiFi adapters & compatibility
- [README.md](../Docs/README.md) - Full documentation

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] Step 1 installed Python without errors
- [ ] Step 2 completed WiFi configuration
- [ ] Step 3 enabled systemd service
- [ ] `python3 nexus-wifi-radar-pi.py` launches the app
- [ ] WiFi networks appear in the scan list
- [ ] Audio beep works (`bash 4-Utils/test-audio.sh`)
- [ ] App auto-starts after reboot

**All checked? 🎉 You're ready to scan!**

---

**Questions?** See HARDWARE_SETUP.md or QUICK_REFERENCE.md in the Docs folder.
