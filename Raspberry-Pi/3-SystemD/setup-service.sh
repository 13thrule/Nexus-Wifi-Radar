#!/bin/bash
# NEXUS WiFi Radar - Systemd Service Setup
# Enables auto-launch on Pi boot

SERVICE_FILE="nexus-scanner.service"
INSTALL_DIR="$(pwd)/.."
APP_PATH="$INSTALL_DIR/nexus-wifi-radar-pi.py"

echo "Setting up systemd service for NEXUS..."
echo "App path: $APP_PATH"

# Create systemd service file
cat > /tmp/nexus-scanner.service << EOF
[Unit]
Description=NEXUS WiFi Radar Scanner
After=network.target
StartLimitIntervalSec=0

[Service]
Type=simple
User=$SUDO_USER
WorkingDirectory=$INSTALL_DIR
ExecStart=/usr/bin/python3 $APP_PATH
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Install service
cp /tmp/nexus-scanner.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable nexus-scanner

echo "✅ Service installed and enabled!"
echo ""
echo "Start now: sudo systemctl start nexus-scanner"
echo "View logs: sudo journalctl -u nexus-scanner -f"
echo "Stop:      sudo systemctl stop nexus-scanner"
echo "Disable:   sudo systemctl disable nexus-scanner"
