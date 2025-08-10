#!/bin/bash
# Raspberry Pi Dashcam Auto-Start Setup Script

echo "=== Raspberry Pi Dashcam Auto-Start Setup ==="
echo ""

# 1. Copy files to Pi
echo "1. Copy your files to Raspberry Pi:"
echo "   scp dashcam_simple.py pi@your-pi-ip:/home/pi/dashcam/"
echo "   scp dashcam.service pi@your-pi-ip:/home/pi/"
echo ""

# 2. Install dependencies
echo "2. Install dependencies on Pi:"
echo "   sudo apt update"
echo "   sudo apt install python3-opencv python3-pip"
echo ""

# 3. Setup systemd service
echo "3. Setup auto-start service:"
echo "   sudo cp /home/pi/dashcam.service /etc/systemd/system/"
echo "   sudo systemctl daemon-reload"
echo "   sudo systemctl enable dashcam.service"
echo ""

# 4. Test the service
echo "4. Test the service:"
echo "   sudo systemctl start dashcam.service"
echo "   sudo systemctl status dashcam.service"
echo ""

# 5. Check logs
echo "5. View logs:"
echo "   sudo journalctl -u dashcam.service -f"
echo "   tail -f /home/pi/dashcam/dashcam.log"
echo ""

# 6. Control commands
echo "6. Service control commands:"
echo "   sudo systemctl start dashcam.service    # Start manually"
echo "   sudo systemctl stop dashcam.service     # Stop service"
echo "   sudo systemctl restart dashcam.service  # Restart service"
echo "   sudo systemctl disable dashcam.service  # Disable auto-start"
echo ""

echo "=== Additional Car Setup Tips ==="
echo ""

echo "For reliable car operation, also consider:"
echo ""
echo "A. Power Management:"
echo "   - Use a proper car power adapter for Pi"
echo "   - Consider adding a UPS/battery backup"
echo "   - Setup graceful shutdown on power loss"
echo ""

echo "B. Camera mounting:"
echo "   - Mount camera securely to windshield"
echo "   - Ensure good view and stable connection"
echo "   - Protect from temperature extremes"
echo ""

echo "C. Storage optimization:"
echo "   - Use high-quality, high-endurance SD card"
echo "   - Consider using external USB drive for recordings"
echo "   - Setup log rotation to prevent filling storage"
echo ""

echo "D. Network setup (optional):"
echo "   - Setup WiFi hotspot for remote access"
echo "   - Configure SSH for remote maintenance"
echo ""

echo "=== Done ==="
