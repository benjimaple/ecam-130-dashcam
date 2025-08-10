#!/usr/bin/env python3
"""
Simple Dashcam Script - No File Logging (to avoid permission issues)
Uses print statements only until we fix permissions
"""
import cv2
import os
import time
import platform
import shutil
from datetime import datetime

# Config
CAMERA_INDEX = 0  # Try camera 0 first (usually works on Pi)
# Use expanduser to get correct home directory
OUTPUT_DIR = os.path.expanduser("~/dashcam")
SEGMENT_SECONDS = 30
MIN_FREE_SPACE_PERCENT = 20
MIN_FREE_SPACE_GB = 2
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS = 30

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)
print(f"Output directory: {OUTPUT_DIR}")
print(f"Current user: {os.getenv('USER', 'unknown')}")


def get_output_path():
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return os.path.join(OUTPUT_DIR, f"{ts}.mp4")


def get_disk_usage():
    """Get disk usage information"""
    total, used, free = shutil.disk_usage(OUTPUT_DIR)
    total_gb = total / (1024**3)
    used_gb = used / (1024**3)
    free_gb = free / (1024**3)
    free_percent = (free / total) * 100
    return total_gb, used_gb, free_gb, free_percent


def cleanup_old_files():
    """Remove old files based on available disk space"""
    try:
        total_gb, used_gb, free_gb, free_percent = get_disk_usage()
        print(
            f"Disk usage: {used_gb:.1f}GB used, {free_gb:.1f}GB free ({free_percent:.1f}% free)"
        )

        min_free_gb = max(MIN_FREE_SPACE_GB, (MIN_FREE_SPACE_PERCENT / 100) * total_gb)

        if free_gb < min_free_gb:
            print(f"Low disk space! Need to free up {min_free_gb - free_gb:.1f}GB")

            files = sorted(
                [
                    os.path.join(OUTPUT_DIR, f)
                    for f in os.listdir(OUTPUT_DIR)
                    if f.endswith(".mp4")
                ],
                key=os.path.getmtime,
            )

            for file_path in files:
                if free_gb >= min_free_gb:
                    break

                file_size_gb = os.path.getsize(file_path) / (1024**3)
                os.remove(file_path)
                free_gb += file_size_gb
                print(
                    f"Deleted: {os.path.basename(file_path)} (freed {file_size_gb:.2f}GB)"
                )

            print(f"Cleanup complete. Free space: {free_gb:.1f}GB")
        else:
            print(f"Sufficient free space: {free_gb:.1f}GB")
    except Exception as e:
        print(f"Storage cleanup error: {e}")


def check_cameras():
    """Check available cameras"""
    print("Checking available cameras...")
    available = []
    for i in range(3):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available.append(i)
            print(f"✅ Camera {i} available")
            cap.release()
        else:
            print(f"❌ Camera {i} not available")
    return available


# Main program
print("=== Simple Dashcam Starting ===")
print(f"Python version: {platform.python_version()}")
print(f"OpenCV version: {cv2.__version__}")

# Check cameras
available_cameras = check_cameras()
if not available_cameras:
    print("ERROR: No cameras found!")
    exit(1)

# Use first available camera
CAMERA_INDEX = available_cameras[0]
print(f"Using camera {CAMERA_INDEX}")

# Initialize camera
cap = cv2.VideoCapture(CAMERA_INDEX)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
cap.set(cv2.CAP_PROP_FPS, FPS)

if not cap.isOpened():
    print("ERROR: Cannot open camera")
    exit(1)

actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
print(f"Camera resolution: {actual_width}x{actual_height}")

# Display storage info
total_gb, used_gb, free_gb, free_percent = get_disk_usage()
min_free_gb = max(MIN_FREE_SPACE_GB, (MIN_FREE_SPACE_PERCENT / 100) * total_gb)
print(f"Storage: {free_gb:.1f}GB free of {total_gb:.1f}GB total")
print(f"Will maintain minimum: {min_free_gb:.1f}GB free")

print("Starting recording loop...")

try:
    while True:
        output_path = get_output_path()
        print(f"Recording to {output_path}")

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(output_path, fourcc, FPS, (actual_width, actual_height))

        if not out.isOpened():
            print("ERROR: Cannot create video writer")
            break

        start_time = time.time()
        frame_count = 0

        while time.time() - start_time < SEGMENT_SECONDS:
            ret, frame = cap.read()
            if not ret:
                print("Frame capture failed")
                break

            # Add timestamp
            cv2.putText(
                frame,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2,
            )

            out.write(frame)
            frame_count += 1

        out.release()

        elapsed = time.time() - start_time
        fps = frame_count / elapsed if elapsed > 0 else 0
        print(
            f"Segment complete: {frame_count} frames in {elapsed:.2f}s (avg FPS: {fps:.1f})"
        )

        cleanup_old_files()

except KeyboardInterrupt:
    print("Stopping dashcam...")
except Exception as e:
    print(f"ERROR: {e}")

cap.release()
print("Dashcam stopped.")
