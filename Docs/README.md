# NEXUS WiFi Scanner - Raspberry Pi Edition

## Overview

This is the Raspberry Pi version of the NEXUS WiFi Security Scanner. It provides the same powerful WiFi scanning and threat analysis capabilities, optimized for Raspberry Pi hardware with support for USB peripherals (keyboard, trackpad) and USB power.

## Project Structure

```
RaspberryPi-Edition/
├── README.md                    ← You are here
├── HARDWARE_SETUP.md            Hardware configuration & wiring
├── Installation/                Installation scripts & guides
│   ├── install.sh              Main installation script
│   ├── setup_os.sh             OS configuration script
│   └── requirements.txt         Python dependencies
├── Drivers/                     USB & peripheral drivers
│   ├── trackpad_driver.py       Trackpad/mouse driver support
│   ├── keyboard_driver.py       Keyboard driver support
│   └── usb_power.sh             USB power configuration
├── Config/                      Configuration files
│   ├── boot.conf                Boot configuration
│   └── usb_config.conf          USB device configuration
├── Scripts/                     Utility scripts
│   ├── wifi_calibrate.py        WiFi range calibration
│   ├── system_monitor.py        System resource monitor
│   └── auto_launch.sh           Auto-start on boot
└── gui_scanner_rpi.py           Modified GUI for Raspberry Pi
```

## Quick Start

### 1. Hardware Requirements

- **Raspberry Pi 4 Model B** (4GB or 8GB RAM recommended)
- **USB WiFi Adapter** (compatible with Linux)
- **USB Keyboard** (for input)
- **USB Trackpad/Mouse** (for navigation)
- **USB Power Supply** (5V 3A minimum)
- **7-inch LCD Touchscreen** (optional, for better UX)
- **Case** (with USB hub support)

### 2. Installation (5-10 minutes)

```bash
# 1. Copy Raspberry Pi edition to your RPi
scp -r RaspberryPi-Edition/ pi@raspberrypi:~/

# 2. SSH into your Raspberry Pi
ssh pi@raspberrypi

# 3. Run installation script
cd ~/RaspberryPi-Edition
sudo bash Installation/install.sh

# 4. Launch the scanner
python3 gui_scanner_rpi.py
```

### 3. Hardware Setup

See [HARDWARE_SETUP.md](HARDWARE_SETUP.md) for:
- USB hub configuration
- WiFi adapter setup
- Keyboard/trackpad drivers
- Power management
- Display configuration

## Features

✅ **Full Scanning Capabilities**
- 500ft+ WiFi detection range
- Real-time network monitoring
- Encryption analysis

✅ **Optimized for Raspberry Pi**
- Reduced memory footprint
- Efficient CPU usage
- Touch screen support ready

✅ **USB Peripheral Support**
- Keyboard input
- Trackpad/mouse
- USB hub compatible

✅ **USB Power**
- 5V USB power input
- Integrated power management
- Battery-ready (with UPS)

## System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RPi Model | Pi 3 Model B | Pi 4 Model B+ |
| RAM | 2GB | 4GB+ |
| Storage | 16GB SD | 32GB+ SD |
| Python | 3.7 | 3.9+ |
| Display | SSH Terminal | 7" LCD |

## Installation Steps

### Step 1: Prepare Raspberry Pi OS

```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install required system packages
sudo apt-get install -y python3-pip python3-tk git
```

### Step 2: Install Dependencies

```bash
cd ~/RaspberryPi-Edition
sudo pip3 install -r Installation/requirements.txt
```

### Step 3: Configure USB Devices

```bash
# Configure keyboard & trackpad
sudo bash Drivers/keyboard_driver.py
sudo bash Drivers/trackpad_driver.py

# Configure USB power
sudo bash Drivers/usb_power.sh
```

### Step 4: Launch Scanner

```bash
# Run the scanner
python3 gui_scanner_rpi.py

# Or setup auto-launch on boot
sudo bash Scripts/auto_launch.sh
```

## Hardware Wiring

See [HARDWARE_SETUP.md](HARDWARE_SETUP.md) for detailed wiring diagrams including:
- USB Hub connections
- Power input connections
- Keyboard/Trackpad setup
- Display connections (if using LCD)

## Configuration

### USB Configuration (`Config/usb_config.conf`)

```ini
[USB]
power_input = /dev/ttyUSB0
hub_enabled = true
max_devices = 5

[DEVICES]
keyboard = /dev/input/event0
trackpad = /dev/input/event1
wifi_adapter = wlan0
```

### Boot Configuration (`Config/boot.conf`)

```ini
[BOOT]
auto_start = true
start_delay = 5
gui_mode = touchscreen
```

## Scripts

### Auto-Launch on Boot
```bash
sudo bash Scripts/auto_launch.sh
```

### Calibrate WiFi Range
```bash
python3 Scripts/wifi_calibrate.py
```

### Monitor System Resources
```bash
python3 Scripts/system_monitor.py
```

## Keyboard Shortcuts (Same as Desktop)

| Key | Function |
|-----|----------|
| F1-F6 | Change UI themes |
| SPACEBAR | Start/stop scan |
| E | Export results |
| R | Reset data |
| S | View statistics |

## Touchscreen Controls

If using 7" LCD touchscreen:
- **Tap** buttons instead of clicking
- **Swipe** to scroll in tabs
- **Two-finger pinch** for zoom on radar
- **Long press** for context menu

## Performance Notes

**Raspberry Pi 3:**
- Expect 10-15 FPS animation
- ~8-12 networks scanned
- Adequate for basic use

**Raspberry Pi 4:**
- Full 20 FPS animation
- 16+ networks scanned
- Professional-grade performance

## USB Hub Requirements

For all peripherals, use a powered USB hub:
- WiFi Adapter (1 port)
- Keyboard (1 port)
- Trackpad (1 port)
- Power input (1 port)

**Recommended:** 4-port powered USB hub (5V 3A)

## Troubleshooting

### Keyboard/Trackpad Not Detected
```bash
# Check USB devices
lsusb

# Check input devices
cat /proc/bus/input/devices

# Re-run driver setup
sudo bash Drivers/keyboard_driver.py
```

### WiFi Adapter Not Found
```bash
# Check WiFi interfaces
iwconfig

# Check detected adapters
lsusb | grep WiFi

# Reload drivers
sudo modprobe -r rt2800usb
sudo modprobe rt2800usb
```

### Scanner Won't Start
```bash
# Check Python version
python3 --version  # Should be 3.7+

# Check Tkinter
python3 -c "import tkinter; print('OK')"

# Check display
echo $DISPLAY
# Should show :0 or similar
```

### Performance Issues

1. **Reduce animation speed:** Set effects slider to 0.5x
2. **Disable effects:** Toggle effects OFF
3. **Close background apps:** Free up RAM
4. **Monitor resources:** Run `python3 Scripts/system_monitor.py`

## Building Custom Hardware Case

Recommended enclosure setup:
```
┌─────────────────────────┐
│   7" LCD Display        │
├─────────────────────────┤
│   Raspberry Pi 4        │
│                         │
│   USB Hub (inside)      │
├─────────────────────────┤
│  USB Connections:       │
│  ├─ WiFi Adapter        │
│  ├─ Keyboard            │
│  ├─ Trackpad            │
│  └─ Power Input         │
└─────────────────────────┘
```

## Extending the Project

Want to add features?

1. **Modify GUI:** Edit `gui_scanner_rpi.py`
2. **Add scripts:** Create in `Scripts/`
3. **Drivers:** Add to `Drivers/`
4. **Configuration:** Update `Config/` files

## Support & Documentation

- **Hardware Setup:** See `HARDWARE_SETUP.md`
- **Installation Help:** See `Installation/` folder
- **Driver Issues:** See `Drivers/README.md`
- **Main Documentation:** See `../Docs/` folder

## Version Info

- **Base Version:** NEXUS v2.0
- **RPi Edition:** v1.0
- **Python:** 3.7+
- **Tkinter:** Required
- **Linux:** Raspberry Pi OS

## License & Attribution

Raspberry Pi Edition based on NEXUS WiFi Scanner v2.0

Original project maintained and optimized for Raspberry Pi hardware.

---

**Ready to go?** Start with [HARDWARE_SETUP.md](HARDWARE_SETUP.md)

**Need help?** Check `Installation/README.md` or the main `../Docs/` guides
