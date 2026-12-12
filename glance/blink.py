"""Eye-aspect-ratio based closed-eye detection, used for the pause/resume gesture."""

import math
import time

from glance.landmarks import LEFT_EYE_EAR, RIGHT_EYE_EAR

EAR_CLOSED_THRESHOLD = 0.21


def _dist(a, b) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def _eye_aspect_ratio(face_landmarks, indices) -> float:
    p1, p2, p3, p4, p5, p6 = (face_landmarks[i] for i in indices)
    vertical = _dist(p2, p6) + _dist(p3, p5)
    horizontal = 2 * _dist(p1, p4)
    if horizontal == 0:
        return 1.0
    return vertical / horizontal


def eyes_closed(face_landmarks) -> bool:
    left = _eye_aspect_ratio(face_landmarks, LEFT_EYE_EAR)
    right = _eye_aspect_ratio(face_landmarks, RIGHT_EYE_EAR)
    return (left + right) / 2 < EAR_CLOSED_THRESHOLD


class EyesClosedHoldDetector:
    """Fires once when the eyes have been continuously closed for `hold_s` seconds."""

    def __init__(self, hold_s: float):
        self.hold_s = hold_s
        self._closed_since: float | None = None
        self._fired = False

    def update(self, closed: bool) -> bool:
        now = time.monotonic()
        if not closed:
            self._closed_since = None
            self._fired = False
            return False

        if self._closed_since is None:
            self._closed_since = now

        if not self._fired and now - self._closed_since >= self.hold_s:
            self._fired = True
            return True
        return False
