#!/bin/bash
# NEXUS WiFi Radar - Complete Installation Script
# Run with: sudo bash install-nexus.sh

echo "╔════════════════════════════════════════╗"
echo "║  NEXUS WiFi Radar - Full Setup         ║"
echo "║  Raspberry Pi Edition                  ║"
echo "╚════════════════════════════════════════╝"

if [ "$EUID" -ne 0 ]; then 
  echo "❌ Please run with sudo: sudo bash install-nexus.sh"
  exit 1
fi

echo ""
echo "📦 Step 1: Installing dependencies..."
bash 1-Setup/install.sh || exit 1

echo ""
echo "⚙️  Step 2: Configuring system..."
bash 2-Config/configure.sh || exit 1

echo ""
echo "🚀 Step 3: Setting up auto-launch..."
bash 3-SystemD/setup-service.sh || exit 1

echo ""
echo "✅ Setup complete!"
echo ""
echo "Test the app:"
echo "  python3 nexus-wifi-radar-pi.py"
echo ""
echo "View logs:"
echo "  sudo journalctl -u nexus-scanner -f"
echo ""
echo "Disable auto-start:"
echo "  sudo systemctl disable nexus-scanner"
