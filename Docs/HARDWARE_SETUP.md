# Raspberry Pi WiFi Scanner - Hardware Setup Guide

## Complete Hardware Configuration & Wiring

## Part 1: Components Checklist

### Essential Components

```
☐ Raspberry Pi 4 Model B (4GB or 8GB RAM)
☐ USB WiFi Adapter (RTL8188EUS, TP-Link TL-WN722N, or compatible)
☐ Powered USB Hub (4-port, 5V 3A minimum)
☐ USB Keyboard (any standard USB keyboard)
☐ USB Trackpad/Mouse (USB-powered)
☐ USB Power Supply (5V 3A or better)
☐ 32GB+ Micro SD Card (Class 10, UHS-I)
☐ Micro HDMI Cable (for display)
☐ Case/Enclosure (with USB hub space)
```

### Optional Components

```
☐ 7-inch LCD Touchscreen (HDMI)
☐ Cooling Fan/Heatsink
☐ USB Battery Pack (5V 20000mAh+ for portability)
☐ Audio Outputs (USB speakers)
```

## Part 2: Physical Assembly

### Step 1: Prepare the Enclosure

```
┌─────────────────────────────────────────┐
│      7" LCD Touchscreen (optional)      │
├─────────────────────────────────────────┤
│                                         │
│      Raspberry Pi 4 (mounted)           │
│      ┌─────────────────────┐            │
│      │ CPU    Cooling Fan  │            │
│      │ RAM    Heatsink     │            │
│      └─────────────────────┘            │
│                                         │
│      USB Hub (mounted below)            │
│      ┌─────────────────────┐            │
│      │ Port 1: WiFi        │            │
│      │ Port 2: Keyboard    │            │
│      │ Port 3: Trackpad    │            │
│      │ Port 4: Power In    │            │
│      └─────────────────────┘            │
│                                         │
└─────────────────────────────────────────┘
```

### Step 2: Install Cooling Solution

**Option A: Passive Heatsinks**
```
1. Clean Raspberry Pi surface with isopropyl alcohol
2. Remove adhesive backing from heatsinks
3. Apply to:
   - CPU (larger heatsink)
   - RAM chips (medium heatsinks)
   - USB controller (small heatsink)
4. Leave 5mm space between heatsinks for airflow
```

**Option B: Active Fan**
```
1. Mount fan above Raspberry Pi with 2cm clearance
2. Connect 5V pin to RPi GPIO pin 4 (5V)
3. Connect GND to GPIO pin 6 (GND)
4. Configure PWM in `Config/boot.conf`
```

### Step 3: Connect USB Hub

**Internal USB Hub Wiring:**

```
Raspberry Pi 4 USB 3.0 Port
           ↓
    [Power USB Hub]
           ↓
    ┌──────┴──────┬──────────┬──────────┐
    ↓             ↓          ↓          ↓
  WiFi        Keyboard    Trackpad  Power In
  Adapter
```

**Connection Steps:**
1. Mount USB hub inside case
2. Connect Raspberry Pi USB 3.0 port to hub's upstream port
3. Connect devices to hub ports (see below)

### Step 4: Connect USB Devices

#### WiFi Adapter (Port 1)
```
USB Hub Port 1
    ↓
  [USB WiFi Adapter]
    ↓
Raspberry Pi wlan0 interface
```

#### Keyboard (Port 2)
```
USB Hub Port 2
    ↓
  [USB Keyboard]
    ↓
/dev/input/event0 (or check with: cat /proc/bus/input/devices)
```

#### Trackpad/Mouse (Port 3)
```
USB Hub Port 3
    ↓
  [USB Trackpad]
    ↓
/dev/input/event1 (or check with: cat /proc/bus/input/devices)
```

#### Power Input (Port 4)
```
USB Hub Port 4
    ↓
  [5V Power Supply]
    ↓
Raspberry Pi 5V power input
```

## Part 3: GPIO & Pinout

### Raspberry Pi 4 Pinout Reference

```
        ┌─────────┐
        │ RPi 4   │
        │         │
3V3  [1]│ ● ●     │[2]  5V        ← Power input from USB hub
GPIO2[3]│ ● ●     │[4]  5V
GPIO3[5]│ ● ●     │[6]  GND
GPIO4[7]│ ● ●     │[8]  GPIO14    ← UART TX
GPIO17[11]│ ● ●   │[12] GPIO18    ← PWM (if using fan)
GPIO27[13]│ ● ●   │[14] GND
GPIO22[15]│ ● ●   │[16] GPIO23
3V3  [17]│ ● ●    │[18] GPIO24
GPIO10[19]│ ● ●   │[20] GND
GPIO9 [21]│ ● ●   │[22] GPIO25
GPIO11[23]│ ● ●   │[24] GPIO8
GND  [25]│ ● ●    │[26] GPIO7
GPIO0 [27]│ ● ●   │[28] GPIO1
GPIO5 [29]│ ● ●   │[30] GND
GPIO6 [31]│ ● ●   │[32] GPIO12    ← PWM (fan alternative)
GPIO13[33]│ ● ●   │[34] GND
GPIO19[35]│ ● ●   │[36] GPIO16
GPIO26[37]│ ● ●   │[38] GPIO20
GND  [39]│ ● ●    │[40] GPIO21
        └─────────┘
```

### USB Power Connection (5V Line)

```
5V Power Supply (+5V, GND)
          ↓
    [USB Cable]
          ↓
    [USB Hub Port 4]
          ↓
    [Powered Hub 5V Output]
          ↓
Raspberry Pi 5V Input Pin
(USB-C power connector)
```

## Part 4: Display Setup (Optional)

### HDMI Display Connection

```
Raspberry Pi HDMI Port
       ↓
  [HDMI Cable]
       ↓
7" LCD Display
```

### Touchscreen Configuration

If using 7" LCD with touchscreen:

1. **Enable I2C:**
   ```bash
   sudo raspi-config
   # Navigate to: Interface Options → I2C → Enable
   ```

2. **Verify display detected:**
   ```bash
   i2cdetect -y 1
   ```

3. **Install touchscreen drivers:**
   ```bash
   sudo apt-get install -y xserver-xorg-input-libinput
   ```

### Orientation (if needed)

Edit `/boot/config.txt`:
```
# Rotate display 0°, 90°, 180°, or 270°
display_hdmi_rotate=0
```

## Part 5: Power Management

### USB Power Flow Diagram

```
5V/3A Power Supply
       ↓
   USB Cable
       ↓
Powered USB Hub
       ↓
    ┌──┴──┬─────┬─────┬──────┐
    ↓     ↓     ↓     ↓      ↓
  WiFi Keyboard Pad Reserved Raspberry Pi
  Adapter                    5V Input
```

### Power Consumption

| Component | Current | Notes |
|-----------|---------|-------|
| Raspberry Pi 4 | 600-800mA | Idle: 200-300mA |
| WiFi Adapter | 200-400mA | During scan |
| USB Hub | 100mA | Pass-through |
| Keyboard | 50-100mA | Low power |
| Trackpad | 50-100mA | Low power |
| LCD Display | 300-500mA | If connected |
| **TOTAL** | **1.5-2.5A** | 5V 3A supply recommended |

### Battery Backup (Optional)

For portable operation with USB battery:

```
5V Battery Pack (20000mAh+)
       ↓
   USB Cable
       ↓
Powered USB Hub
       ↓
[Same as above]
```

**Runtime:** ~8 hours with 20000mAh battery

## Part 6: Cable Management

### Recommended Cable Layout

```
┌─────────────────────────────────────┐
│  Raspberry Pi in Case               │
│                                     │
│  USB-C Power Input → ┐              │
│                      ↓              │
│  USB 3.0 Hub Port ───┤              │
│                      ↓              │
│  ┌───────────────────┼───────────┐  │
│  │  WiFi  Kbd  Pad   │ Power In  │  │
│  └───────────┬───────┴───────────┘  │
│              ↓                       │
│  [Exits case through cable port]    │
│                                     │
└─────────────────────────────────────┘
        ↓         ↓        ↓        ↓
     [WiFi]  [Keyboard] [Pad]  [Power]
```

## Part 7: Device Configuration Files

### `/Config/usb_config.conf`

```ini
[USB_DEVICES]
# WiFi Adapter
wifi_device = /dev/ttyUSB0
wifi_interface = wlan0
wifi_driver = rtl8xxxu

# Keyboard
keyboard_device = /dev/input/event0
keyboard_type = keyboard

# Trackpad
trackpad_device = /dev/input/event1
trackpad_type = trackpad
trackpad_speed = 1.5

# Power Management
power_device = /dev/ttyUSB0
power_mode = usb_powered

[USB_HUB]
hub_enabled = true
max_devices = 4
port_1 = wifi
port_2 = keyboard
port_3 = trackpad
port_4 = power_in
```

## Part 8: Installation Verification

After assembly, verify everything with:

```bash
# Check USB devices
lsusb

# Expected output:
# - USB WiFi Adapter
# - USB Keyboard
# - USB Trackpad/Mouse
# - USB Hub

# Check input devices
cat /proc/bus/input/devices

# Check WiFi interface
iwconfig

# Test keyboard
cat /dev/input/event0 | od -c
# (Press keys on keyboard - should show output)

# Test trackpad
cat /dev/input/event1 | od -c
# (Move mouse/trackpad - should show output)

# Test power
vcgencmd measure_volts
# Should show: volt=5.0V (if powered via USB hub)
```

## Part 9: Troubleshooting Hardware

### USB Devices Not Detected

```bash
# 1. Check USB connections
lsusb

# 2. If device missing, try:
sudo dmesg | tail -20
# Look for connection errors

# 3. Reseat USB connections
# 4. Try different USB port on hub
# 5. Restart Raspberry Pi
```

### Keyboard Not Working

```bash
# 1. Check if detected
lsusb | grep -i keyboard

# 2. Check input device
cat /proc/bus/input/devices | grep -A5 Keyboard

# 3. Manually probe device
sudo python3 Drivers/keyboard_driver.py
```

### Trackpad Not Working

```bash
# 1. Check if detected
lsusb | grep -i mouse

# 2. Check input device
cat /proc/bus/input/devices | grep -A5 mouse

# 3. Test input
sudo python3 Drivers/trackpad_driver.py
```

### WiFi Adapter Not Detected

```bash
# 1. Check USB connection
lsusb | grep WiFi

# 2. Check kernel driver
dmesg | grep rtl8188

# 3. Load driver manually
sudo modprobe rtl8xxxu

# 4. Create udev rule
sudo nano /etc/udev/rules.d/99-wifi-adapter.rules
# Add: SUBSYSTEM=="usb", ATTRS{idVendor}=="0bda", ATTRS{idProduct}=="8188", MODE="0666"
```

### Overheating Issues

```bash
# 1. Monitor temperature
vcgencmd measure_temp

# 2. If > 80°C:
   - Add active cooling (fan)
   - Improve ventilation in case
   - Reduce ambient temperature
   - Lower animation speed in scanner (0.5x)

# 3. Check running processes
top

# 4. Kill unnecessary processes
sudo systemctl disable bluetooth
sudo systemctl disable ssh
```

## Complete Shopping List

### Budget Option (~$80)
- Raspberry Pi 4 2GB: $35
- USB Hub (4-port): $15
- WiFi Adapter (USB): $12
- USB Keyboard: $10
- USB Trackpad: $8

### Pro Option (~$150)
- Raspberry Pi 4 8GB: $75
- Powered USB Hub: $25
- WiFi Adapter (RTL8188EUS): $15
- Mechanical Keyboard: $20
- Trackpad (precision): $15

### Portable Option (~$200)
- Above + 7" LCD Display: $40
- USB Battery Pack 20000mAh: $35
- Professional Case: $30

---

**Hardware setup complete!** Now proceed with `Installation/install.sh`
