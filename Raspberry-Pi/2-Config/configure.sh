#!/bin/bash
# NEXUS WiFi Radar - System Configuration
# Sets up Pi for optimal scanning

echo "🔧 Configuring system for NEXUS..."

# Enable WiFi if disabled
echo "Checking WiFi..."
rfkill unblock wifi 2>/dev/null
rfkill unblock wlan 2>/dev/null

# Update display settings for better fullscreen
echo "Configuring display..."
sed -i 's/#hdmi_force_hotplug=1/hdmi_force_hotplug=1/' /boot/firmware/config.txt 2>/dev/null || true

# Optimize for performance
echo "Optimizing system..."
echo "gpu_mem=128" >> /boot/firmware/config.txt 2>/dev/null || true

# Create config directory if needed
mkdir -p ~/.config/nexus-wifi-radar

# Set permissions
chmod +x ../*.py
chmod +x ../*.sh 2>/dev/null || true

echo "✅ System configured!"
echo "You may need to reboot for some changes:"
echo "  sudo reboot"
