import cv2
import os
import time
import platform
import shutil
import logging
from datetime import datetime

# Config
CAMERA_INDEX = 1
if platform.system() == "Darwin":  # macOS
    OUTPUT_DIR = os.path.expanduser("~/dashcam")
else:  # Raspberry Pi/Linux
    # Use current user's home directory instead of hardcoded 'pi'
    import getpass

    current_user = getpass.getuser()
    OUTPUT_DIR = f"/home/{current_user}/dashcam"
SEGMENT_SECONDS = 30
# Storage management (keep 20% of disk free)
MIN_FREE_SPACE_PERCENT = 20
MIN_FREE_SPACE_GB = 2  # Always keep at least 2GB free
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS = 30

os.makedirs(OUTPUT_DIR, exist_ok=True)


# Setup logging
def setup_logging():
    log_file = os.path.join(OUTPUT_DIR, "dashcam.log")

    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Setup root logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


def log_print(message, level="info"):
    """Print to console and log to file"""
    if level == "error":
        logging.error(message)
    elif level == "warning":
        logging.warning(message)
    else:
        logging.info(message)


# Initialize logging
logger = setup_logging()
log_print("Dashcam system starting...")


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
    total_gb, used_gb, free_gb, free_percent = get_disk_usage()

    log_print(
        f"Disk usage: {used_gb:.1f}GB used, {free_gb:.1f}GB free ({free_percent:.1f}% free)"
    )

    # Check if we need to free up space
    min_free_gb = max(MIN_FREE_SPACE_GB, (MIN_FREE_SPACE_PERCENT / 100) * total_gb)

    if free_gb < min_free_gb:
        log_print(
            f"Low disk space! Need to free up {min_free_gb - free_gb:.1f}GB", "warning"
        )

        # Get all video files sorted by age (oldest first)
        files = sorted(
            [
                os.path.join(OUTPUT_DIR, f)
                for f in os.listdir(OUTPUT_DIR)
                if f.endswith(".mp4")
            ],
            key=os.path.getmtime,
        )

        # Delete oldest files until we have enough space
        for file_path in files:
            if free_gb >= min_free_gb:
                break

            file_size_gb = os.path.getsize(file_path) / (1024**3)
            os.remove(file_path)
            free_gb += file_size_gb
            log_print(
                f"Deleted: {os.path.basename(file_path)} (freed {file_size_gb:.2f}GB)"
            )

        log_print(f"Cleanup complete. Free space: {free_gb:.1f}GB")
    else:
        log_print(f"Sufficient free space: {free_gb:.1f}GB")


# Simple camera setup
cap = cv2.VideoCapture(CAMERA_INDEX)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
cap.set(cv2.CAP_PROP_FPS, FPS)

if not cap.isOpened():
    log_print("Error: Cannot open camera", "error")
    exit()

actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
log_print(f"Camera resolution: {actual_width}x{actual_height}")

# Display initial storage info
total_gb, used_gb, free_gb, free_percent = get_disk_usage()
min_free_gb = max(MIN_FREE_SPACE_GB, (MIN_FREE_SPACE_PERCENT / 100) * total_gb)
log_print(f"=== Storage Information ===")
log_print(f"Total disk space: {total_gb:.1f}GB")
log_print(f"Used: {used_gb:.1f}GB ({100-free_percent:.1f}%)")
log_print(f"Available: {free_gb:.1f}GB ({free_percent:.1f}%)")
log_print(f"Will maintain minimum: {min_free_gb:.1f}GB free")
log_print(f"Maximum recording space: {free_gb - min_free_gb:.1f}GB")
log_print("=" * 30)

try:
    while True:
        output_path = get_output_path()
        log_print(f"Recording to {output_path}")
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(output_path, fourcc, FPS, (actual_width, actual_height))

        start_time = time.time()
        frame_count = 0

        # SIMPLE VERSION - No manual timing control
        while time.time() - start_time < SEGMENT_SECONDS:
            ret, frame = cap.read()
            if not ret:
                log_print("Frame capture failed.", "error")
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

        elapsed = time.time() - start_time
        actual_fps = frame_count / elapsed
        log_print(
            f"Recorded {frame_count} frames in {elapsed:.2f}s (avg FPS: {actual_fps:.1f})"
        )

        out.release()
        cleanup_old_files()

except KeyboardInterrupt:
    log_print("Stopping dashcam...")

cap.release()
log_print("Dashcam system stopped.")
