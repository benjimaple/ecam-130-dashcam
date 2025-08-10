#!/usr/bin/env python3
"""
Car Dashcam Script - Enhanced for Raspberry Pi Auto-Start
Includes better error handling and recovery for car environment
"""
import cv2
import os
import sys
import time
import platform
import shutil
import logging
import signal
import subprocess
from datetime import datetime

# Config
CAMERA_INDEX = 0  # Usually 0 on Pi
OUTPUT_DIR = "/home/pi/dashcam"
SEGMENT_SECONDS = 300  # 5 minutes for real dashcam use
MIN_FREE_SPACE_PERCENT = 20
MIN_FREE_SPACE_GB = 2
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS = 30

# Car-specific settings
MAX_RESTART_ATTEMPTS = 5
RESTART_DELAY = 30  # seconds between restart attempts
CAMERA_RETRY_DELAY = 5  # seconds between camera reconnection attempts

os.makedirs(OUTPUT_DIR, exist_ok=True)


class DashcamSystem:
    def __init__(self):
        self.setup_logging()
        self.running = True
        self.cap = None
        self.restart_count = 0

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGTERM, self.signal_handler)
        signal.signal(signal.SIGINT, self.signal_handler)

    def setup_logging(self):
        """Setup logging with rotation"""
        log_file = os.path.join(OUTPUT_DIR, "dashcam.log")

        # Setup rotating log files
        from logging.handlers import RotatingFileHandler

        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        )

        self.logger = logging.getLogger()
        self.logger.setLevel(logging.INFO)

        # Rotating file handler (max 10MB, keep 5 files)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=10 * 1024 * 1024, backupCount=5
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def log(self, message, level="info"):
        """Log message with appropriate level"""
        if level == "error":
            self.logger.error(message)
        elif level == "warning":
            self.logger.warning(message)
        else:
            self.logger.info(message)

    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        self.log(f"Received signal {signum}, shutting down gracefully...")
        self.running = False
        if self.cap:
            self.cap.release()
        sys.exit(0)

    def initialize_camera(self):
        """Initialize camera with retry logic"""
        for attempt in range(3):
            try:
                self.log(f"Initializing camera (attempt {attempt + 1}/3)")
                self.cap = cv2.VideoCapture(CAMERA_INDEX)
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
                self.cap.set(cv2.CAP_PROP_FPS, FPS)
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

                if self.cap.isOpened():
                    actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    self.log(f"Camera initialized: {actual_width}x{actual_height}")
                    return True
                else:
                    self.log(
                        f"Camera failed to open on attempt {attempt + 1}", "warning"
                    )

            except Exception as e:
                self.log(f"Camera initialization error: {e}", "error")

            time.sleep(CAMERA_RETRY_DELAY)

        return False

    def get_disk_usage(self):
        """Get disk usage information"""
        total, used, free = shutil.disk_usage(OUTPUT_DIR)
        return total / (1024**3), used / (1024**3), free / (1024**3)

    def cleanup_storage(self):
        """Clean up old files based on disk space"""
        try:
            total_gb, used_gb, free_gb = self.get_disk_usage()
            min_free_gb = max(
                MIN_FREE_SPACE_GB, (MIN_FREE_SPACE_PERCENT / 100) * total_gb
            )

            if free_gb < min_free_gb:
                self.log(
                    f"Low disk space: {free_gb:.1f}GB free, need {min_free_gb:.1f}GB",
                    "warning",
                )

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
                    self.log(f"Deleted: {os.path.basename(file_path)}")

                self.log(f"Cleanup complete: {free_gb:.1f}GB free")

        except Exception as e:
            self.log(f"Storage cleanup error: {e}", "error")

    def record_segment(self):
        """Record one video segment"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            output_path = os.path.join(OUTPUT_DIR, f"{timestamp}.mp4")

            self.log(f"Starting segment: {os.path.basename(output_path)}")

            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            out = cv2.VideoWriter(
                output_path, fourcc, FPS, (actual_width, actual_height)
            )

            start_time = time.time()
            frame_count = 0

            while (time.time() - start_time < SEGMENT_SECONDS) and self.running:
                ret, frame = self.cap.read()
                if not ret:
                    self.log("Frame capture failed", "error")
                    break

                # Add timestamp overlay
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
            self.log(f"Segment complete: {frame_count} frames, {fps:.1f} FPS")

            return True

        except Exception as e:
            self.log(f"Recording error: {e}", "error")
            return False

    def run(self):
        """Main dashcam loop"""
        self.log("=== Car Dashcam System Starting ===")

        # Display system info
        total_gb, used_gb, free_gb = self.get_disk_usage()
        self.log(f"Storage: {free_gb:.1f}GB free of {total_gb:.1f}GB total")

        while self.running and self.restart_count < MAX_RESTART_ATTEMPTS:
            try:
                # Initialize camera
                if not self.initialize_camera():
                    self.log("Failed to initialize camera", "error")
                    self.restart_count += 1
                    time.sleep(RESTART_DELAY)
                    continue

                self.restart_count = 0  # Reset on successful start

                # Main recording loop
                while self.running:
                    # Clean up storage before each segment
                    self.cleanup_storage()

                    # Record segment
                    if not self.record_segment():
                        self.log("Segment recording failed, restarting...", "error")
                        break

            except Exception as e:
                self.log(f"System error: {e}", "error")
                self.restart_count += 1

            finally:
                if self.cap:
                    self.cap.release()
                    self.cap = None

            if self.running and self.restart_count < MAX_RESTART_ATTEMPTS:
                self.log(
                    f"Restarting system (attempt {self.restart_count + 1}/{MAX_RESTART_ATTEMPTS})"
                )
                time.sleep(RESTART_DELAY)

        self.log("=== Car Dashcam System Stopped ===")


if __name__ == "__main__":
    dashcam = DashcamSystem()
    dashcam.run()
