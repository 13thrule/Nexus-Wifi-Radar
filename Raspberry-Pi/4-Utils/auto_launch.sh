#!/bin/bash
#
# NEXUS WiFi Scanner - Raspberry Pi Auto-Launch Setup
# Configures systemd service for automatic startup on boot
#

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}NEXUS WiFi Scanner - Auto-Launch Setup${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}\n"

# Check for root
if [[ $EUID -ne 0 ]]; then
    echo -e "${RED}✗ This script must be run as root${NC}"
    echo "   Run: sudo bash auto_launch.sh"
    exit 1
fi

# Configuration
NEXUS_USER="${NEXUS_USER:-pi}"
NEXUS_HOME="/home/$NEXUS_USER"
NEXUS_APP_PATH="/opt/nexus-scanner"
GUI_SCRIPT="gui_scanner_rpi.py"

echo -e "${YELLOW}🔧 Auto-Launch Configuration${NC}"
echo -e "  User: $NEXUS_USER"
echo -e "  Home: $NEXUS_HOME"
echo -e "  App Path: $NEXUS_APP_PATH\n"

# Function: Create systemd service
create_systemd_service() {
    echo -e "${YELLOW}📋 Creating systemd service...${NC}"
    
    service_file="/etc/systemd/system/nexus-scanner.service"
    
    cat > "$service_file" << EOF
[Unit]
Description=NEXUS WiFi Scanner
After=network.target display-manager.service
Wants=display-manager.service

[Service]
Type=simple
User=$NEXUS_USER
WorkingDirectory=$NEXUS_APP_PATH
Environment="DISPLAY=:0"
Environment="XAUTHORITY=$NEXUS_HOME/.Xauthority"
ExecStart=/usr/bin/python3 $NEXUS_APP_PATH/$GUI_SCRIPT
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=graphical.target
EOF
    
    echo -e "${GREEN}✓ Service file created: $service_file${NC}"
}

# Function: Create socket activation (optional)
create_socket_activation() {
    echo -e "\n${YELLOW}🔌 Creating socket activation (optional)...${NC}"
    
    socket_file="/etc/systemd/system/nexus-scanner.socket"
    
    cat > "$socket_file" << EOF
[Unit]
Description=NEXUS WiFi Scanner Socket
Before=nexus-scanner.service

[Socket]
ListenStream=9090
Accept=no

[Install]
WantedBy=sockets.target
EOF
    
    echo -e "${GREEN}✓ Socket file created: $socket_file${NC}"
    echo -e "  (Optional: allows remote connections on port 9090)"
}

# Function: Create timer for periodic scans
create_periodic_timer() {
    echo -e "\n${YELLOW}⏰ Creating periodic scan timer (optional)...${NC}"
    
    timer_file="/etc/systemd/system/nexus-scanner-periodic.timer"
    service_file="/etc/systemd/system/nexus-scanner-periodic.service"
    
    # Timer - runs every 30 minutes
    cat > "$timer_file" << EOF
[Unit]
Description=NEXUS WiFi Scanner Periodic Scan
Requires=nexus-scanner-periodic.service

[Timer]
OnBootSec=5min
OnUnitActiveSec=30min
Unit=nexus-scanner-periodic.service

[Install]
WantedBy=timers.target
EOF
    
    # Service - runs the scan
    cat > "$service_file" << EOF
[Unit]
Description=NEXUS WiFi Scanner Periodic Scan Service
ConditionPathExists=$NEXUS_APP_PATH/$GUI_SCRIPT

[Service]
Type=simple
User=$NEXUS_USER
WorkingDirectory=$NEXUS_APP_PATH
ExecStart=/usr/bin/python3 $NEXUS_APP_PATH/$GUI_SCRIPT --scan-only
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
    
    echo -e "${GREEN}✓ Timer files created${NC}"
    echo -e "  ${timer_file}"
    echo -e "  ${service_file}"
}

# Function: Configure X11 for display
configure_display() {
    echo -e "\n${YELLOW}🖥️  Configuring Display Settings...${NC}"
    
    # Check if X11 is installed
    if ! command -v Xvfb &> /dev/null && [ ! -d /etc/X11/xorg.conf.d ]; then
        echo -e "${YELLOW}⚠ X11 not found (headless setup)${NC}"
        return 1
    fi
    
    # Create X11 config for NEXUS
    x11_config="/etc/X11/xorg.conf.d/99-nexus-scanner.conf"
    
    cat > "$x11_config" << EOF
# NEXUS WiFi Scanner X11 Configuration

Section "Monitor"
    Identifier "HDMI-1"
    Option "Rotate" "Normal"
EndSection

Section "Screen"
    Identifier "Screen0"
    Monitor "HDMI-1"
    DefaultDepth 24
    SubSection "Display"
        Depth 24
        Modes "1920x1080" "1280x1024" "1024x768" "800x600"
    EndSubSection
EndSection
EOF
    
    echo -e "${GREEN}✓ X11 configuration created: $x11_config${NC}"
}

# Function: Create environment file
create_environment_file() {
    echo -e "\n${YELLOW}🌍 Creating environment configuration...${NC}"
    
    env_file="/etc/default/nexus-scanner"
    
    cat > "$env_file" << EOF
# NEXUS WiFi Scanner Environment Configuration

# Display settings
DISPLAY=:0
XAUTHORITY=/home/$NEXUS_USER/.Xauthority

# Application settings
NEXUS_MODE=rpi
NEXUS_APP_PATH=$NEXUS_APP_PATH
NEXUS_CONFIG_DIR=/home/$NEXUS_USER/.config/nexus-scanner
NEXUS_LOG_DIR=/var/log/nexus-scanner

# WiFi scanning settings
NEXUS_SCAN_INTERVAL=30
NEXUS_THREAT_DETECTION=true
NEXUS_AUDIO_SONAR=true

# Performance tuning
NEXUS_ANIMATION_FPS=15
NEXUS_UPDATE_FREQUENCY=5

# Hardware settings
NEXUS_GPIO_ENABLED=true
NEXUS_USB_MONITORING=true
NEXUS_THERMAL_MONITORING=true
EOF
    
    echo -e "${GREEN}✓ Environment file created: $env_file${NC}"
}

# Function: Setup crontab entries
setup_crontab() {
    echo -e "\n${YELLOW}⏱️  Setting up cron jobs (optional)...${NC}"
    
    cron_file="/etc/cron.d/nexus-scanner"
    
    cat > "$cron_file" << EOF
# NEXUS WiFi Scanner Cron Jobs

# Backup scans every night at 1 AM
0 1 * * * $NEXUS_USER cd $NEXUS_APP_PATH && /usr/bin/python3 -c "import shutil; shutil.copy('/var/log/nexus-scanner/latest_scan.csv', '/opt/nexus-scanner/backups/')" 2>/dev/null || true

# Rotate logs weekly
0 2 * * 0 find /var/log/nexus-scanner -mtime +7 -delete

# Health check every 6 hours
0 */6 * * * systemctl is-active --quiet nexus-scanner || systemctl start nexus-scanner
EOF
    
    chmod 644 "$cron_file"
    echo -e "${GREEN}✓ Cron jobs configured: $cron_file${NC}"
}

# Function: Enable and start service
enable_service() {
    echo -e "\n${YELLOW}🚀 Enabling auto-start...${NC}"
    
    # Reload systemd daemon
    systemctl daemon-reload
    echo -e "${GREEN}✓ systemd daemon reloaded${NC}"
    
    # Enable the service
    systemctl enable nexus-scanner.service
    echo -e "${GREEN}✓ nexus-scanner.service enabled for auto-start${NC}"
    
    # Optional: Enable timer
    if [ -f /etc/systemd/system/nexus-scanner-periodic.timer ]; then
        systemctl enable nexus-scanner-periodic.timer
        echo -e "${GREEN}✓ nexus-scanner-periodic.timer enabled${NC}"
    fi
}

# Function: Show management commands
show_commands() {
    echo -e "\n${YELLOW}📖 Service Management Commands:${NC}"
    echo -e "  ${BLUE}Start service:${NC}"
    echo -e "    sudo systemctl start nexus-scanner"
    echo -e "\n  ${BLUE}Stop service:${NC}"
    echo -e "    sudo systemctl stop nexus-scanner"
    echo -e "\n  ${BLUE}Restart service:${NC}"
    echo -e "    sudo systemctl restart nexus-scanner"
    echo -e "\n  ${BLUE}Check status:${NC}"
    echo -e "    sudo systemctl status nexus-scanner"
    echo -e "\n  ${BLUE}View logs:${NC}"
    echo -e "    sudo journalctl -u nexus-scanner -f"
    echo -e "\n  ${BLUE}Enable at boot:${NC}"
    echo -e "    sudo systemctl enable nexus-scanner"
    echo -e "\n  ${BLUE}Disable at boot:${NC}"
    echo -e "    sudo systemctl disable nexus-scanner"
}

# Function: Test the service
test_service() {
    echo -e "\n${YELLOW}🧪 Testing service configuration...${NC}"
    
    # Check if service file exists
    if [ -f /etc/systemd/system/nexus-scanner.service ]; then
        echo -e "${GREEN}✓ Service file exists${NC}"
        
        # Validate syntax
        if systemd-analyze verify /etc/systemd/system/nexus-scanner.service 2>/dev/null; then
            echo -e "${GREEN}✓ Service configuration is valid${NC}"
        else
            echo -e "${YELLOW}⚠ Service configuration validation failed${NC}"
        fi
    fi
    
    # Check if Python script exists
    if [ -f "$NEXUS_APP_PATH/$GUI_SCRIPT" ]; then
        echo -e "${GREEN}✓ GUI script exists: $NEXUS_APP_PATH/$GUI_SCRIPT${NC}"
    else
        echo -e "${YELLOW}⚠ GUI script not found (will be created during installation)${NC}"
    fi
    
    # Check user exists
    if id "$NEXUS_USER" &>/dev/null; then
        echo -e "${GREEN}✓ User '$NEXUS_USER' exists${NC}"
    else
        echo -e "${RED}✗ User '$NEXUS_USER' not found${NC}"
        echo -e "   Create with: sudo useradd -m $NEXUS_USER"
    fi
}

# Main execution
main() {
    create_systemd_service
    create_socket_activation
    create_periodic_timer
    configure_display
    create_environment_file
    setup_crontab
    enable_service
    test_service
    show_commands
    
    echo -e "\n${GREEN}═══════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}✓ Auto-Launch Setup Complete!${NC}"
    echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}\n"
    
    echo -e "📝 Next Steps:"
    echo -e "  1. Verify the main GUI script exists at: $NEXUS_APP_PATH/$GUI_SCRIPT"
    echo -e "  2. Test manually: python3 $NEXUS_APP_PATH/$GUI_SCRIPT"
    echo -e "  3. Start the service: sudo systemctl start nexus-scanner"
    echo -e "  4. Check status: sudo systemctl status nexus-scanner"
    echo -e "  5. View logs: sudo journalctl -u nexus-scanner -f"
    echo -e "\n  The service will automatically start on boot!"
    echo -e "\n"
}

main
