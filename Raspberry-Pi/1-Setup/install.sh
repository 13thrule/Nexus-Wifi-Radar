#!/bin/bash
# NEXUS WiFi Radar - Installation & Dependencies
# Installs Python, pip, and required packages

echo "📦 Installing dependencies for NEXUS..."

# Update package manager
echo "Updating package lists..."
sudo apt-get update

# Install Python and pip
echo "Installing Python3..."
sudo apt-get install -y python3 python3-pip

# Install system dependencies
echo "Installing system libraries..."
sudo apt-get install -y \
  python3-tk \
  python3-dev \
  wireless-tools \
  wpasupplicant \
  alsa-utils \
  pulseaudio

# Install Python packages from requirements
if [ -f "requirements.txt" ]; then
  echo "Installing Python packages..."
  pip3 install -r requirements.txt
else
  echo "Installing Python packages (manual list)..."
  pip3 install pillow
fi

# Fix any potential ALSA issues
sudo usermod -a -G audio $USER 2>/dev/null || true

echo "✅ Installation complete!"
echo "Next step: Run 2-Config/configure.sh"
pip3 install --upgrade pip
pip3 install tkinter  # Should be pre-installed, but ensure it
pip3 install pillow  # For image support
pip3 install numpy   # For numerical operations (optional)

