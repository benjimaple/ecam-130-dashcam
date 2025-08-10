import cv2
import os
import time
import platform
from datetime import datetime

# Config
CAMERA_INDEX = 1  # Use external camera (See3CAM_130) for better control
# Platform-aware output directory
if platform.system() == "Darwin":  # macOS
    OUTPUT_DIR = os.path.expanduser("~/dashcam")
else:  # Raspberry Pi/Linux
    OUTPUT_DIR = "/home/pi/dashcam"
SEGMENT_SECONDS = 30  # Shorter segments for testing
MAX_FILES = 100
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS = 30

os.makedirs(OUTPUT_DIR, exist_ok=True)


def check_available_cameras():
    """Check which camera indices are available"""
    available_cameras = []
    for i in range(5):  # Check first 5 indices
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available_cameras.append(i)
            cap.release()
    return available_cameras


def get_output_path():
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return os.path.join(OUTPUT_DIR, f"{ts}.mp4")


def cleanup_old_files():
    files = sorted(
        [
            os.path.join(OUTPUT_DIR, f)
            for f in os.listdir(OUTPUT_DIR)
            if f.endswith(".mp4")
        ],
        key=os.path.getmtime,
    )
    if len(files) > MAX_FILES:
        for f in files[: len(files) - MAX_FILES]:
            os.remove(f)


# Check available cameras
print("Checking available cameras...")
available_cameras = check_available_cameras()
if available_cameras:
    print(f"Available cameras: {available_cameras}")
    if CAMERA_INDEX not in available_cameras:
        print(
            f"Camera index {CAMERA_INDEX} not available, using {available_cameras[0]}"
        )
        CAMERA_INDEX = available_cameras[0]
else:
    print("No cameras detected!")
    exit(1)

cap = cv2.VideoCapture(CAMERA_INDEX)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
cap.set(cv2.CAP_PROP_FPS, FPS)

# Additional camera settings for better control
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer to avoid lag

if not cap.isOpened():
    print("Error: Cannot open camera")
    exit()

actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
actual_fps = cap.get(cv2.CAP_PROP_FPS)
print(f"Camera resolution: {actual_width}x{actual_height}")
print(f"Camera FPS: {actual_fps} (requested: {FPS})")

try:
    while True:
        output_path = get_output_path()
        print(f"Recording to {output_path}")
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(output_path, fourcc, FPS, (actual_width, actual_height))

        start_time = time.time()
        frame_count = 0

        while time.time() - start_time < SEGMENT_SECONDS:
            ret, frame = cap.read()
            if not ret:
                print("Frame capture failed.")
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

        elapsed = time.time() - start_time
        actual_fps_recorded = frame_count / elapsed
        print(
            f"Segment completed: {frame_count} frames in {elapsed:.2f}s (avg FPS: {actual_fps_recorded:.1f})"
        )

        out.release()
        cleanup_old_files()
except KeyboardInterrupt:
    print("Stopping dashcam...")

cap.release()
