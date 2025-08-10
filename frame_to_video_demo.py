#!/usr/bin/env python3
"""
Demonstration of frame-to-video conversion process
"""
import cv2
import numpy as np
import os
from datetime import datetime


def demonstrate_frame_to_video():
    print("=== Frame to Video Conversion Demo ===\n")

    # Create output directory
    output_dir = os.path.expanduser("~/dashcam/demo")
    os.makedirs(output_dir, exist_ok=True)

    # Video parameters
    width, height = 640, 480
    fps = 10  # Slower for demonstration
    duration_seconds = 3
    total_frames = fps * duration_seconds

    print(f"Creating video:")
    print(f"- Resolution: {width}x{height}")
    print(f"- FPS: {fps}")
    print(f"- Duration: {duration_seconds} seconds")
    print(f"- Total frames needed: {total_frames}")
    print()

    # Setup video writer
    output_path = os.path.join(output_dir, "frame_demo.mp4")
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    print("Creating frames and adding to video...")

    # Create frames one by one
    for frame_num in range(total_frames):
        print(f"Creating frame {frame_num + 1}/{total_frames}")

        # Create a frame (image) - starts as black
        frame = np.zeros((height, width, 3), dtype=np.uint8)

        # Add visual content to frame
        # Change color over time
        color_intensity = int((frame_num / total_frames) * 255)
        frame[:, :] = [color_intensity, 100, 255 - color_intensity]  # BGR format

        # Add frame number text
        cv2.putText(
            frame,
            f"Frame: {frame_num + 1}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 255),
            2,
        )

        # Add timestamp
        cv2.putText(
            frame,
            f"Time: {frame_num/fps:.1f}s",
            (10, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )

        # Add moving circle
        center_x = int((frame_num / total_frames) * width)
        cv2.circle(frame, (center_x, height // 2), 20, (0, 255, 0), -1)

        # Write frame to video
        out.write(frame)

        # Show frame info
        print(f"  Frame shape: {frame.shape}")
        print(f"  Frame data type: {frame.dtype}")
        print(f"  Memory size: {frame.nbytes} bytes")
        print()

    # Finalize video
    out.release()

    print(f"✅ Video created: {output_path}")
    print(f"📁 File size: {os.path.getsize(output_path)} bytes")

    # Analyze the created video
    print("\n=== Analyzing Created Video ===")
    cap = cv2.VideoCapture(output_path)

    video_fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    video_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    video_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    video_duration = frame_count / video_fps

    print(f"Video properties:")
    print(f"- FPS: {video_fps}")
    print(f"- Frame count: {frame_count}")
    print(f"- Resolution: {video_width}x{video_height}")
    print(f"- Duration: {video_duration:.1f} seconds")

    cap.release()
    return output_path


if __name__ == "__main__":
    video_path = demonstrate_frame_to_video()
    print(f"\n🎬 You can play the demo video: {video_path}")
