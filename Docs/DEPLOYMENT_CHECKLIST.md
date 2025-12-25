# 🚀 NEXUS CYBERDECK - DEPLOYMENT CHECKLIST

## Pre-Deployment (PC/Mac)

### Preparation
- [ ] Download/clone NEXUS scanner repository
- [ ] Verify Python 3.8+ installed
- [ ] Test `gui_scanner_rpi_DEMO.py` on Windows
  - [ ] GUI loads successfully
  - [ ] Mock network data displays
  - [ ] Audio sonar beeps work (test toggle)
  - [ ] Radar animation runs
  - [ ] All 5 tabs functional
  - [ ] All 4 themes cycle
- [ ] Prepare microSD card (32GB+)
- [ ] Have Raspberry Pi ready (4GB+ RAM, 5V 3A PSU)
- [ ] Prepare display (HDMI monitor or touchscreen)
- [ ] Prepare accessories (case, cables, keyboard/mouse)

### File Preparation
- [ ] `gui_scanner_rpi_PROD.py` - Production scanner (ready)
- [ ] `build_cyberdeck_os.sh` - OS builder script (ready)
- [ ] `setup_cyberdeck.sh` - Pi setup script (ready)
- [ ] `nexus-scanner.service` - Systemd service (ready)
- [ ] Documentation files (ready)
  - [ ] `CYBERDECK_FULL_GUIDE.md`
  - [ ] `QUICK_REFERENCE.md`

## Hardware Setup

### Physical Assembly
- [ ] Assemble Pi in case (if using case)
- [ ] Mount display on stand
- [ ] Connect power supply to Pi (don't power on yet)
- [ ] Connect HDMI to display
- [ ] Connect audio (3.5mm or USB speakers)
- [ ] Optional: Connect keyboard/mouse or prepare touchscreen

### Connections Checklist
```
Pi Power      [✓ 5V 3A USB-C]
HDMI          [✓ To display]
WiFi          [✓ Built-in, antenna positioned]
Audio Output  [✓ 3.5mm or USB]
GPIO          [✓ Optional - for LEDs/buttons]
Network       [✓ Ethernet optional for setup]
USB           [✓ For keyboard/mouse]
```

## OS Installation

### Flash microSD Card
- [ ] Download Raspberry Pi OS Bookworm 64-bit Lite
  - URL: https://www.raspberrypi.org/software/operating-systems/
- [ ] Use Raspberry Pi Imager or Balena Etcher
- [ ] Select: `nexus_cyberdeck.img` (or base OS to customize)
- [ ] Select: microSD card device
- [ ] Flash and wait for completion
- [ ] Eject SD card safely
- [ ] Insert into Raspberry Pi

### First Boot
- [ ] Power on Raspberry Pi
- [ ] System boots to desktop (or directly to scanner)
- [ ] Wait 30-60 seconds for initialization
- [ ] Observe:
  - [ ] Desktop loads (if not in direct boot mode)
  - [ ] Scanner window opens
  - [ ] No error messages
  - [ ] Display shows correctly
  - [ ] Temperature is normal (not thermal throttling)

## Pi Configuration

### SSH Into Device (Optional)
```bash
ssh pi@nexus-cyberdeck.local
# or
ssh pi@raspberrypi.local
# Default password: cyberdeck (CHANGE IT!)
```

### Run Setup Script (Recommended)
- [ ] SCP files to Pi or use git clone
- [ ] Run: `bash setup_cyberdeck.sh`
- [ ] Script will:
  - [ ] Update system packages
  - [ ] Install dependencies
  - [ ] Copy scanner to `/opt/`
  - [ ] Install systemd service
  - [ ] Set up auto-boot
  - [ ] Configure audio
  - [ ] Enable WiFi scanning permissions

### Manual Setup (Alternative)
If not using setup script:
- [ ] Install Python packages: `sudo apt install python3-tk wireless-tools`
- [ ] Copy scanner: `sudo cp gui_scanner_rpi_PROD.py /opt/nexus_scanner.py`
- [ ] Copy service: `sudo cp nexus-scanner.service /etc/systemd/system/`
- [ ] Enable service: `sudo systemctl enable nexus-scanner`
- [ ] Set permissions: `sudo usermod -a -G netdev pi`

## Security Hardening

### Critical Changes
- [ ] Change default password: `passwd`
  - Old: `cyberdeck` → New: `[strong password]`
- [ ] Disable SSH password auth (use key-based if remote access needed)
  - Edit: `sudo nano /etc/ssh/sshd_config`
  - Set: `PasswordAuthentication no`
  - Restart: `sudo systemctl restart ssh`
- [ ] Update system: `sudo apt update && sudo apt upgrade -y`
- [ ] Remove unused packages
  - [ ] Bluetooth: `sudo systemctl disable bluetooth`
  - [ ] Cups (printing): `sudo apt remove --purge cups`
  - [ ] Avahi (mDNS): `sudo systemctl disable avahi-daemon`

### Recommended
- [ ] Enable firewall: `sudo ufw enable`
  - [ ] Allow SSH: `sudo ufw allow 22/tcp` (if needed)
  - [ ] Block everything else by default
- [ ] Disable root login: Already disabled by default
- [ ] Regular backups of `/var/log/nexus/`
- [ ] Monitor system logs: `journalctl -u nexus-scanner -f`

## Testing & Validation

### Scanner Functionality
- [ ] Power on Raspberry Pi
- [ ] Wait for scanner to auto-launch
- [ ] Verify scanner window opens fullscreen
- [ ] Check GUI renders correctly:
  - [ ] Header displays (⚡ NEXUS CYBERDECK ⚡)
  - [ ] Control buttons visible (SCAN, AUDIO, THEME)
  - [ ] Network list area displayed
  - [ ] Stats panel shows
- [ ] Click "🔍 SCAN" button:
  - [ ] Scanning starts (status shows "SCANNING")
  - [ ] Mock networks appear in list (or real networks if connected to WiFi)
  - [ ] Signal strength percentages display (0-100%)
  - [ ] Networks sort by strength (highest first)
- [ ] Verify Radar tab:
  - [ ] Radar canvas displays
  - [ ] Networks shown as blips
  - [ ] Stronger signals = closer to edge
  - [ ] Weaker signals = closer to center
  - [ ] Scan line animates

### Audio Testing
- [ ] Click "🔊 AUDIO ON":
  - [ ] Button changes to "🔇 AUDIO OFF"
  - [ ] Button color changes to red
  - [ ] Beep sounds start playing (sonar audio)
  - [ ] Frequency varies with signal strength
- [ ] Listen to audio:
  - [ ] High signal = High pitch
  - [ ] Low signal = Low pitch
  - [ ] Audio repeats in cycles
- [ ] Click "🔇 AUDIO OFF":
  - [ ] Audio stops
  - [ ] Button reverts to "🔊 AUDIO ON"
  - [ ] Button color changes back

### Theme Testing
- [ ] Click "🎨 THEME" multiple times:
  - [ ] Colors cycle (Green → Cyan → Purple → Red)
  - [ ] Each theme clearly different
  - [ ] Text readable on all themes
  - [ ] No display corruption

### All Tabs Verification
- [ ] **SCAN Tab**:
  - [ ] Networks list visible
  - [ ] Shows SSID, Signal %, Channel, Security, Speed
  - [ ] Sorts by strength
  - [ ] Updates in real-time
- [ ] **RADAR Tab**:
  - [ ] Radar circle displayed
  - [ ] Grid lines visible
  - [ ] Networks shown as dots/blips
  - [ ] Scan line animates
- [ ] **THREATS Tab** (if implemented):
  - [ ] Shows vulnerability assessment
  - [ ] CRITICAL networks marked red (WEP/Open)
  - [ ] SECURE networks marked green (WPA3)
- [ ] **STATS Tab** (if implemented):
  - [ ] Shows network statistics
  - [ ] Displays encryption breakdown
  - [ ] Shows signal distribution
- [ ] **EVENTS Tab** (if implemented):
  - [ ] Event log visible
  - [ ] Timestamps present
  - [ ] Color-coded by severity

### Performance Check
- [ ] CPU usage reasonable (<40% idle):
  - Check: `top` or system monitor
- [ ] Memory usage acceptable (<300MB):
  - Check: `free -h`
- [ ] Temperature normal (< 60°C):
  - Check: `vcgencmd measure_temp`
- [ ] No excessive disk I/O
- [ ] Responsive UI (no lag)

### WiFi Scanning Performance
- [ ] Networks detected within 10 seconds
- [ ] Scanning completes without timeout
- [ ] Signal strengths stable (variation ±2%)
- [ ] Can detect networks:
  - [ ] Close range (5-10 ft)
  - [ ] Medium range (50-100 ft)
  - [ ] Far range (150+ ft)
- [ ] Detects both 2.4GHz and 5GHz bands (if available)

## Service Verification

### Systemd Service Status
```bash
# Check service is enabled
sudo systemctl is-enabled nexus-scanner
# Output: enabled

# Check service is running
sudo systemctl is-active nexus-scanner
# Output: active

# View detailed status
sudo systemctl status nexus-scanner

# View service logs
sudo journalctl -u nexus-scanner -n 20
```

### Auto-Boot Testing
- [ ] Restart Pi: `sudo reboot`
- [ ] Wait 30 seconds for full boot
- [ ] Scanner launches automatically
- [ ] Scanning begins without manual interaction
- [ ] Event log shows startup timestamp

### Manual Service Control
- [ ] Stop service: `sudo systemctl stop nexus-scanner`
  - [ ] Scanner window closes
  - [ ] No errors in logs
- [ ] Start service: `sudo systemctl start nexus-scanner`
  - [ ] Scanner window reopens
  - [ ] Scanning resumes
- [ ] Restart service: `sudo systemctl restart nexus-scanner`
  - [ ] Brief pause then resumes

## Remote Access (Optional)

### SSH Access
- [ ] SSH enabled on Pi: `sudo systemctl status ssh`
- [ ] Can connect from PC: `ssh pi@<IP>`
- [ ] Port 22 listening (if accessible): `netstat -an | grep 22`

### Remote Monitoring
- [ ] View logs remotely:
  ```bash
  ssh pi@<IP> journalctl -u nexus-scanner -f
  ```
- [ ] Check stats remotely:
  ```bash
  ssh pi@<IP> vcgencmd measure_temp
  ssh pi@<IP> free -h
  ```

## Backup & Recovery

### Create Backup Image
- [ ] Shut down Pi cleanly: `sudo shutdown -h now`
- [ ] Insert SD card into PC
- [ ] Create image backup:
  ```bash
  sudo dd if=/dev/sdX of=nexus_cyberdeck_backup.img bs=4M status=progress
  ```
- [ ] Compress for storage:
  ```bash
  gzip nexus_cyberdeck_backup.img
  ```
- [ ] Store securely (USB drive or cloud)

### Recovery Procedure
- [ ] If system fails:
  - [ ] Flash backup image to new SD card
  - [ ] Boot and verify functionality
  - [ ] Restore any lost configuration

## Documentation & Training

### User Documentation Ready
- [ ] Print or save `QUICK_REFERENCE.md`
- [ ] Print or save `CYBERDECK_FULL_GUIDE.md`
- [ ] User knows how to:
  - [ ] Start/stop scanning
  - [ ] Toggle audio
  - [ ] Change themes
  - [ ] View different tabs
  - [ ] Interpret threat levels
  - [ ] Read signal strengths
  - [ ] Access logs
  - [ ] Troubleshoot common issues

### Admin Documentation Ready
- [ ] IT admin knows:
  - [ ] How to SSH into device
  - [ ] How to view service logs
  - [ ] How to restart service
  - [ ] How to backup system
  - [ ] How to update software
  - [ ] How to adjust settings
  - [ ] Contact info for support

## Final Verification

### Comprehensive System Test
- [ ] ✅ Hardware working (display, audio, Pi)
- [ ] ✅ OS boots correctly
- [ ] ✅ Scanner launches automatically
- [ ] ✅ All features functional (scan, radar, audio, themes)
- [ ] ✅ WiFi scanning works (real or mock)
- [ ] ✅ Service runs properly
- [ ] ✅ Logs are being created
- [ ] ✅ System is secure
- [ ] ✅ Performance acceptable
- [ ] ✅ User documentation complete

### Sign-Off
- [ ] **Tested By**: ___________________
- [ ] **Date**: ___________________
- [ ] **Status**: ☐ APPROVED | ☐ NEEDS FIXES | ☐ REJECTED
- [ ] **Notes**: ___________________

---

## Troubleshooting Checklist

### If Scanner Doesn't Start
- [ ] Check service status: `sudo systemctl status nexus-scanner`
- [ ] Check logs: `journalctl -u nexus-scanner | tail -20`
- [ ] Verify file exists: `ls -la /opt/nexus_scanner.py`
- [ ] Test manually: `python3 /opt/nexus_scanner.py`
- [ ] Check permissions: `ls -la /opt/ | grep nexus`

### If Audio Doesn't Work
- [ ] Check ALSA: `aplay -l`
- [ ] Test speaker: `speaker-test -t sine -f 1000 -l 1`
- [ ] Check volume: `alsamixer`
- [ ] Check service logs for audio errors

### If WiFi Not Detected
- [ ] Check WiFi interface: `ip link show`
- [ ] Check permissions: `groups pi` (should include `netdev`)
- [ ] Test manual scan: `sudo iwlist wlan0 scan`
- [ ] Check WiFi is enabled: `iwconfig`

### If System Runs Slowly
- [ ] Check CPU temp: `vcgencmd measure_temp`
- [ ] Check memory: `free -h`
- [ ] Check disk space: `df -h`
- [ ] Reduce animation effects
- [ ] Increase scan interval
- [ ] Close other applications

---

**Completion Target**: December 25, 2025  
**System**: Raspberry Pi 4/5 + NEXUS Cyberdeck OS  
**Status**: Ready for Deployment ✅
