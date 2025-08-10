#!/usr/bin/env python3
"""
Camera diagnostics to understand frame rate behavior
"""
import cv2
import time


def diagnose_camera(camera_index=0):
    print(f"=== Camera {camera_index} Diagnostics ===")

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print("Camera not available")
        return

    # Test different FPS settings
    fps_settings = [15, 30, 60]

    for fps in fps_settings:
        print(f"\n--- Testing FPS: {fps} ---")

        # Set FPS
        cap.set(cv2.CAP_PROP_FPS, fps)

        # Get actual values
        actual_fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        print(f"Requested FPS: {fps}")
        print(f"Actual FPS: {actual_fps}")
        print(f"Resolution: {width}x{height}")

        # Measure actual capture rate
        print("Measuring actual capture rate...")
        start_time = time.time()
        frame_count = 0

        for i in range(100):  # Capture 100 frames
            ret, frame = cap.read()
            if ret:
                frame_count += 1

        end_time = time.time()
        elapsed = end_time - start_time
        measured_fps = frame_count / elapsed

        print(f"Measured capture rate: {measured_fps:.1f} FPS")
        print(f"Time for 100 frames: {elapsed:.2f} seconds")

    # Check supported properties
    print(f"\n--- Camera Properties ---")
    props = [
        ("CAP_PROP_FPS", cv2.CAP_PROP_FPS),
        ("CAP_PROP_FRAME_WIDTH", cv2.CAP_PROP_FRAME_WIDTH),
        ("CAP_PROP_FRAME_HEIGHT", cv2.CAP_PROP_FRAME_HEIGHT),
        ("CAP_PROP_BUFFERSIZE", cv2.CAP_PROP_BUFFERSIZE),
    ]

    for name, prop in props:
        try:
            value = cap.get(prop)
            print(f"{name}: {value}")
        except:
            print(f"{name}: Not supported")

    cap.release()


if __name__ == "__main__":
    # Check available cameras
    available_cameras = []
    for i in range(3):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available_cameras.append(i)
            cap.release()

    print(f"Available cameras: {available_cameras}")

    for cam_idx in available_cameras:
        diagnose_camera(cam_idx)
        print("\n" + "=" * 50 + "\n")
