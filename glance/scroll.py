"""Scroll injection via ydotool (works under Wayland, unlike pyautogui)."""

import shutil
import subprocess

from glance.fusion import ScrollDirection


class ScrollInjector:
    def __init__(self, step_lines: int):
        self.step_lines = step_lines
        if shutil.which("ydotool") is None:
            raise RuntimeError(
                "ydotool not found. Install it and start ydotoold — see README for setup."
            )

    def scroll(self, direction: ScrollDirection) -> None:
        if direction == ScrollDirection.NONE:
            return
        amount = self.step_lines * direction.value
        subprocess.run(["ydotool", "wheel", "--", "0", str(amount)], check=False)
