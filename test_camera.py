#!/usr/bin/env python3
"""
Simple camera test script for Mac
"""
import cv2
import time


def test_camera():
    print("Testing camera connection...")

    # Check available cameras
    available_cameras = []
    for i in range(5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available_cameras.append(i)
            ret, frame = cap.read()
            if ret:
                height, width = frame.shape[:2]
                print(f"Camera {i}: {width}x{height}")
            cap.release()

    if not available_cameras:
        print("No cameras found!")
        return False

    print(f"Available cameras: {available_cameras}")

    # Test the first available camera
    camera_index = available_cameras[0]
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        print(f"Failed to open camera {camera_index}")
        return False

    print(f"Testing camera {camera_index}...")
    print("Press 'q' to quit the test")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to capture frame")
            break

        # Add text overlay
        cv2.putText(
            frame,
            f"Camera {camera_index} - Press 'q' to quit",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
        )

        # Display the frame
        cv2.imshow("Camera Test", frame)

        # Break on 'q' key press
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Camera test completed")
    return True


if __name__ == "__main__":
    test_camera()
