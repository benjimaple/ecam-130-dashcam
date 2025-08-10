#!/bin/bash
# Complete Raspberry Pi Dashcam Setup Script

echo "=== Raspberry Pi Dashcam Setup ==="
echo "Current user: $(whoami)"
echo ""

# Step 1: Update system
echo "1. Updating system packages..."
sudo apt update
sudo apt upgrade -y

# Step 2: Install required packages
echo "2. Installing Python and OpenCV..."
sudo apt install -y python3 python3-pip python3-opencv python3-dev
sudo apt install -y libcamera-apps  # For Pi Camera support

# Step 3: Install Python packages
echo "3. Installing additional Python packages..."
pip3 install opencv-python numpy

# Step 4: Create directories
echo "4. Setting up directories..."
USER=$(whoami)
mkdir -p "/home/$USER/dashcam"
chmod 755 "/home/$USER/dashcam"

# Step 5: Copy and setup service file
echo "5. Setting up systemd service..."
# Replace %i with actual username in service file
sed "s/%i/$USER/g" dashcam.service > "/tmp/dashcam.service"
sudo cp "/tmp/dashcam.service" /etc/systemd/system/
sudo systemctl daemon-reload

# Step 6: Enable camera
echo "6. Enabling camera interface..."
# Enable camera in raspi-config (legacy camera support)
sudo raspi-config nonint do_camera 0

# For newer Pi models, enable camera in config.txt
if ! grep -q "start_x=1" /boot/config.txt; then
    echo "start_x=1" | sudo tee -a /boot/config.txt
fi
if ! grep -q "gpu_mem=128" /boot/config.txt; then
    echo "gpu_mem=128" | sudo tee -a /boot/config.txt
fi

# Step 7: Test camera
echo "7. Testing camera access..."
python3 -c "
import cv2
print('Testing camera...')
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print('✅ Camera 0 working')
    cap.release()
else:
    print('❌ Camera 0 failed')
    
# Try camera 1
cap = cv2.VideoCapture(1)
if cap.isOpened():
    print('✅ Camera 1 working')
    cap.release()
else:
    print('❌ Camera 1 failed')
"

# Step 8: Set up service
echo "8. Setting up auto-start service..."
sudo systemctl enable dashcam.service

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Copy your dashcam_simple.py to /home/$USER/dashcam/"
echo "2. Reboot your Pi: sudo reboot"
echo "3. After reboot, check status: sudo systemctl status dashcam.service"
echo "4. View logs: tail -f /home/$USER/dashcam/dashcam.log"
echo ""
echo "Manual service control:"
echo "- Start:   sudo systemctl start dashcam.service"
echo "- Stop:    sudo systemctl stop dashcam.service"
echo "- Status:  sudo systemctl status dashcam.service"
echo "- Logs:    sudo journalctl -u dashcam.service -f"
