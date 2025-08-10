#!/bin/bash
# Quick fix for dashcam permission issues on Pi

echo "=== Fixing Dashcam Permissions ==="
echo "Current user: $(whoami)"
echo ""

USER=$(whoami)

# Stop the service first
echo "1. Stopping dashcam service..."
sudo systemctl stop dashcam.service

# Create dashcam directory with correct permissions
echo "2. Setting up directories and permissions..."
mkdir -p "/home/$USER/dashcam"
sudo chown -R $USER:$USER "/home/$USER/dashcam"
chmod -R 755 "/home/$USER/dashcam"

# Update service file to use correct user and paths
echo "3. Updating service file..."
sudo tee /etc/systemd/system/dashcam.service > /dev/null <<EOF
[Unit]
Description=Dashcam Recording Service
After=network.target graphical-session.target
Wants=network.target

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=/home/$USER/dashcam
ExecStart=/usr/bin/python3 /home/$USER/dashcam/dashcam_simple.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

# Environment variables
Environment=DISPLAY=:0
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
echo "4. Reloading systemd..."
sudo systemctl daemon-reload

# Test script manually first
echo "5. Testing script manually..."
cd "/home/$USER/dashcam"
if [ -f "dashcam_simple.py" ]; then
    echo "Found dashcam_simple.py"
    # Test camera access
    python3 -c "
import cv2
print('Testing camera access...')
try:
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        print('✅ Camera 0 working')
        cap.release()
    else:
        print('❌ Camera 0 failed, trying camera 1...')
        cap = cv2.VideoCapture(1)
        if cap.isOpened():
            print('✅ Camera 1 working')
            cap.release()
        else:
            print('❌ No cameras found')
except Exception as e:
    print(f'❌ Camera test failed: {e}')
"
else
    echo "❌ dashcam_simple.py not found in /home/$USER/dashcam/"
    echo "Please copy the file first!"
    exit 1
fi

# Enable and start service
echo "6. Starting dashcam service..."
sudo systemctl enable dashcam.service
sudo systemctl start dashcam.service

# Check status
echo "7. Checking service status..."
sleep 3
sudo systemctl status dashcam.service --no-pager

echo ""
echo "=== Fix Complete ==="
echo ""
echo "Service control commands:"
echo "- Status:  sudo systemctl status dashcam.service"
echo "- Stop:    sudo systemctl stop dashcam.service" 
echo "- Start:   sudo systemctl start dashcam.service"
echo "- Logs:    sudo journalctl -u dashcam.service -f"
echo "- File log: tail -f /home/$USER/dashcam/dashcam.log"
