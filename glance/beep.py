"""Short audio tones for pause/resume feedback, played without any extra pip dependency."""

import math
import shutil
import struct
import subprocess
import tempfile
import wave

_PLAYER = shutil.which("paplay") or shutil.which("aplay")

SAMPLE_RATE = 44100


def _write_tone_wav(path: str, freq_hz: float, duration_s: float) -> None:
    n_samples = int(SAMPLE_RATE * duration_s)
    with wave.open(path, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SAMPLE_RATE)
        for i in range(n_samples):
            value = int(32767 * 0.3 * math.sin(2 * math.pi * freq_hz * i / SAMPLE_RATE))
            f.writeframes(struct.pack("<h", value))


def _play(freq_hz: float, duration_s: float = 0.15) -> None:
    if _PLAYER is None:
        return
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        _write_tone_wav(tmp.name, freq_hz, duration_s)
        subprocess.run([_PLAYER, tmp.name], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def pause_tone() -> None:
    _play(440.0)  # lower tone for pausing


def resume_tone() -> None:
    _play(880.0)  # higher tone for resuming
