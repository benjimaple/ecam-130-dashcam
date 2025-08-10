#!/bin/bash
# Quick test with basic dashcam script

echo "=== Testing Basic Dashcam ==="

USER=$(whoami)
echo "Current user: $USER"

# Stop current service
echo "Stopping current service..."
sudo systemctl stop dashcam.service

# Test the basic script manually first
echo "Testing basic script manually..."
cd "/home/$USER/dashcam"

if [ -f "dashcam_basic.py" ]; then
    echo "Testing dashcam_basic.py..."
    timeout 10 python3 dashcam_basic.py
    echo "Manual test completed"
else
    echo "ERROR: dashcam_basic.py not found!"
    exit 1
fi

# Update service to use basic script
echo "Updating service to use basic script..."
sudo tee /etc/systemd/system/dashcam.service > /dev/null <<EOF
[Unit]
Description=Dashcam Recording Service
After=network.target
Wants=network.target

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=/home/$USER/dashcam
ExecStart=/usr/bin/python3 /home/$USER/dashcam/dashcam_basic.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

Environment=DISPLAY=:0
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
EOF

# Reload and start
echo "Reloading systemd and starting service..."
sudo systemctl daemon-reload
sudo systemctl start dashcam.service

sleep 3
echo "Service status:"
sudo systemctl status dashcam.service --no-pager

echo ""
echo "To check logs:"
echo "sudo journalctl -u dashcam.service -f"
