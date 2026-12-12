"""Startup calibration: samples neutral head pitch to set a per-session baseline."""

import time

import cv2

from glance.capture import Camera
from glance.head_pose import estimate_pitch_deg
from glance.landmarks import FaceLandmarker

SAMPLE_SECONDS = 2.0


def run_calibration(camera_index: int) -> float:
    """Shows a short countdown, asks the user to face the camera neutrally, and
    returns the average measured pitch to use as the zero baseline."""
    print("Calibrating: look straight at your screen, neutral position...")

    with Camera(camera_index) as camera:
        landmarker = FaceLandmarker()
        try:
            samples = []
            start = time.monotonic()
            while time.monotonic() - start < SAMPLE_SECONDS:
                frame = camera.read()
                if frame is None:
                    continue
                h, w = frame.shape[:2]
                face_landmarks = landmarker.detect(frame)
                if face_landmarks is not None:
                    pitch = estimate_pitch_deg(face_landmarks, w, h)
                    if pitch is not None:
                        samples.append(pitch)

                cv2.putText(
                    frame,
                    "Calibrating... look straight ahead",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2,
                )
                cv2.imshow("glance calibration", frame)
                cv2.waitKey(1)
        finally:
            landmarker.close()
            cv2.destroyAllWindows()

    if not samples:
        raise RuntimeError("Could not detect a face during calibration. Check lighting and camera.")

    baseline = sum(samples) / len(samples)
    print(f"Calibration complete. Baseline pitch: {baseline:.2f} degrees.")
    return baseline
