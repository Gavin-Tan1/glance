"""CLI entry point: ties capture, landmarks, head pose, fusion and scroll together."""

import argparse

import cv2

from glance import beep
from glance.blink import EyesClosedHoldDetector, eyes_closed
from glance.calibrate import run_calibration
from glance.capture import Camera
from glance.config import load_calibration, load_config, save_calibration
from glance.fusion import ScrollDirection, ScrollTrigger
from glance.head_pose import estimate_pitch_deg
from glance.landmarks import FaceLandmarker
from glance.scroll import ScrollInjector


def parse_args():
    parser = argparse.ArgumentParser(description="Scroll your screen by tilting your head.")
    parser.add_argument("--camera-index", type=int, default=None, help="Override the config's camera index.")
    parser.add_argument("--no-preview", action="store_true", help="Run without the debug preview window.")
    parser.add_argument("--recalibrate", action="store_true", help="Force a fresh calibration even if one is saved.")
    parser.add_argument("--dry-run", action="store_true", help="Print scroll events instead of sending them.")
    return parser.parse_args()


def main():
    args = parse_args()
    config = load_config()
    camera_index = args.camera_index if args.camera_index is not None else config.camera_index
    show_preview = config.show_preview and not args.no_preview

    calibration = None if args.recalibrate else load_calibration()
    if calibration is None:
        baseline = run_calibration(camera_index)
        calibration = {"baseline_pitch": baseline}
        save_calibration(calibration)
    baseline_pitch = calibration["baseline_pitch"]

    trigger = ScrollTrigger(
        pitch_threshold_deg=config.pitch_threshold_deg,
        hold_frames=config.trigger_hold_frames,
        repeat_interval_s=config.repeat_interval_s,
    )
    eyes_closed_detector = EyesClosedHoldDetector(hold_s=config.eyes_closed_hold_s)
    scroller = None if args.dry_run else ScrollInjector(step_lines=config.scroll_step_lines)

    paused = False

    print("glance is running. Hold your eyes closed for a bit to pause/resume. Ctrl+C to quit.")

    with Camera(camera_index) as camera:
        landmarker = FaceLandmarker()
        try:
            while True:
                frame = camera.read()
                if frame is None:
                    continue
                h, w = frame.shape[:2]
                face_landmarks = landmarker.detect(frame)

                if face_landmarks is not None:
                    if eyes_closed_detector.update(eyes_closed(face_landmarks)):
                        paused = not paused
                        beep.pause_tone() if paused else beep.resume_tone()

                    if not paused:
                        pitch = estimate_pitch_deg(face_landmarks, w, h)
                        if pitch is not None:
                            direction = trigger.update(pitch - baseline_pitch)
                            if direction != ScrollDirection.NONE:
                                if args.dry_run:
                                    print(f"scroll {direction.name}")
                                else:
                                    scroller.scroll(direction)

                if show_preview:
                    _draw_preview(frame, paused)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord("q"):
                        break
                    if key == ord("r"):
                        baseline_pitch = _recenter(landmarker, camera)
        except KeyboardInterrupt:
            pass
        finally:
            landmarker.close()
            if show_preview:
                cv2.destroyAllWindows()


def _draw_preview(frame, paused: bool) -> None:
    if paused:
        cv2.putText(frame, "PAUSED", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
    cv2.putText(
        frame,
        "r: recenter   q: quit",
        (20, frame.shape[0] - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (200, 200, 200),
        1,
    )
    cv2.imshow("glance", frame)


def _recenter(landmarker: FaceLandmarker, camera: Camera) -> float:
    frame = camera.read()
    if frame is None:
        return 0.0
    h, w = frame.shape[:2]
    face_landmarks = landmarker.detect(frame)
    if face_landmarks is None:
        return 0.0
    pitch = estimate_pitch_deg(face_landmarks, w, h)
    if pitch is None:
        return 0.0
    save_calibration({"baseline_pitch": pitch})
    print(f"Recentered. New baseline pitch: {pitch:.2f} degrees.")
    return pitch


if __name__ == "__main__":
    main()
