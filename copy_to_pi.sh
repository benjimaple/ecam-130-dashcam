#!/bin/bash
# Transfer files from Mac to Raspberry Pi

echo "=== Copying Files to Raspberry Pi ==="
echo ""

# Replace with your Pi's IP address
PI_IP="192.168.0.82"  # Change this to your Pi's actual IP
PI_USER="hello"           # Change this if you use different username

echo "Pi IP: $PI_IP"
echo "Pi User: $PI_USER"
echo ""

# Check if Pi is reachable
echo "Testing connection to Pi..."
if ping -c 1 $PI_IP >/dev/null 2>&1; then
    echo "✅ Pi is reachable"
else
    echo "❌ Cannot reach Pi at $PI_IP"
    echo "Please check:"
    echo "  - Pi is powered on"
    echo "  - Pi is connected to network"
    echo "  - IP address is correct"
    exit 1
fi

echo ""
echo "Copying files..."

# Copy main dashcam script
echo "1. Copying dashcam_simple.py..."
scp dashcam_simple.py $PI_USER@$PI_IP:/home/$PI_USER/

# Copy service file
echo "2. Copying dashcam.service..."
scp dashcam.service $PI_USER@$PI_IP:/home/$PI_USER/

# Copy setup script
echo "3. Copying setup script..."
scp pi_complete_setup.sh $PI_USER@$PI_IP:/home/$PI_USER/
ssh $PI_USER@$PI_IP "chmod +x /home/$PI_USER/pi_complete_setup.sh"

echo ""
echo "✅ Files copied successfully!"
echo ""
echo "Next steps on Raspberry Pi:"
echo "1. SSH into Pi: ssh $PI_USER@$PI_IP"
echo "2. Run setup: ./pi_complete_setup.sh"
echo "3. Reboot Pi: sudo reboot"
echo ""
echo "Or run setup manually:"
echo "ssh $PI_USER@$PI_IP './pi_complete_setup.sh'"
