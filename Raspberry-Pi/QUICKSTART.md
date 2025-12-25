# NEXUS WiFi Radar - Pi Setup Guide

## 🚀 Quick Setup (3 Steps)

### Step 1️⃣ - Install & Dependencies (5 min)
```bash
cd ~/NEXUS-WiFi-Radar/Raspberry-Pi
sudo bash 1-Setup/install.sh
```
**What it does:** Updates system, installs Python + required packages

### Step 2️⃣ - Configure System (2 min)
```bash
sudo bash 2-Config/configure.sh
```
**What it does:** Sets up WiFi, display, and hardware settings

### Step 3️⃣ - Enable Auto-Start (1 min)
```bash
sudo bash 3-SystemD/setup-service.sh
```
**What it does:** Registers NEXUS to launch on boot

---

## ✅ Test It Works
```bash
python3 nexus-wifi-radar-pi.py
```

You should see the app launch with WiFi scanning. Press `CTRL+C` to exit.

---

## 📁 Directory Structure
- `1-Setup/` → Installation scripts (run first!)
- `2-Config/` → System configuration files  
- `3-SystemD/` → Auto-launch service setup
- `4-Utils/` → Calibration & monitoring tools
- `nexus-wifi-radar-pi.py` → Main app (this is it!)

---

## 🔧 Common Issues

**WiFi not scanning?**
```bash
# Check interface
ip link show
# Update app if needed
python3 nexus-wifi-radar-pi.py
```

**App doesn't auto-start?**
```bash
sudo systemctl restart nexus-scanner
sudo systemctl status nexus-scanner
```

**No audio?**
```bash
sudo bash 4-Utils/test-audio.sh
```

---

## 💡 Next Steps
- See `docs/` for full guides
- Customize colors: Edit config in `2-Config/`
- Add GPIO hardware: See `4-Utils/`

That's it! Your cyberdeck is ready. 🎯
