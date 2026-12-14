"""Scroll injection via ydotool (works under Wayland, unlike pyautogui).

Some distro builds of ydotool ship without a `wheel` subcommand, so this sends
repeated arrow-key presses instead of a real mouse-wheel event. It scrolls
line-by-line in most apps, which is close enough for this use case.
"""

import shutil
import subprocess

from glance.fusion import ScrollDirection


class ScrollInjector:
    def __init__(self, step_lines: int):
        self.step_lines = step_lines
        if shutil.which("ydotool") is None:
            raise RuntimeError(
                "ydotool not found. Install it and start ydotoold, see README for setup."
            )

    def scroll(self, direction: ScrollDirection) -> None:
        if direction == ScrollDirection.NONE:
            return
        key = "down" if direction == ScrollDirection.DOWN else "up"
        sequence = [key] * self.step_lines
        subprocess.run(["ydotool", "key", "--key-delay", "10", *sequence], check=False)
