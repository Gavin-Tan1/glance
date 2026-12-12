"""Turns a raw head-pitch reading into a debounced, hold-to-repeat scroll intent."""

import time
from enum import Enum


class ScrollDirection(Enum):
    NONE = 0
    UP = 1
    DOWN = -1


class ScrollTrigger:
    """
    Requires the pitch to clear a dead-zone for `hold_frames` consecutive frames
    before triggering, then repeats every `repeat_interval_s` while the tilt holds,
    and stops the instant pitch returns to neutral.
    """

    def __init__(self, pitch_threshold_deg: float, hold_frames: int, repeat_interval_s: float):
        self.pitch_threshold_deg = pitch_threshold_deg
        self.hold_frames = hold_frames
        self.repeat_interval_s = repeat_interval_s

        self._consecutive_frames = 0
        self._candidate_direction = ScrollDirection.NONE
        self._active_direction = ScrollDirection.NONE
        self._last_fire_time = 0.0

    def update(self, pitch_deg: float) -> ScrollDirection:
        """Call once per frame with the latest (baseline-relative) pitch. Returns
        the direction to scroll this frame, or NONE."""
        if pitch_deg > self.pitch_threshold_deg:
            direction = ScrollDirection.DOWN
        elif pitch_deg < -self.pitch_threshold_deg:
            direction = ScrollDirection.UP
        else:
            direction = ScrollDirection.NONE

        if direction == ScrollDirection.NONE:
            self._consecutive_frames = 0
            self._candidate_direction = ScrollDirection.NONE
            self._active_direction = ScrollDirection.NONE
            return ScrollDirection.NONE

        if direction == self._candidate_direction:
            self._consecutive_frames += 1
        else:
            self._candidate_direction = direction
            self._consecutive_frames = 1

        if self._consecutive_frames < self.hold_frames:
            return ScrollDirection.NONE

        self._active_direction = direction
        now = time.monotonic()
        if now - self._last_fire_time >= self.repeat_interval_s:
            self._last_fire_time = now
            return direction
        return ScrollDirection.NONE
