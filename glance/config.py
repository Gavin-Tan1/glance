"""Loading, saving and defaulting glance's on-disk config and calibration files."""

import json
import os
from dataclasses import asdict, dataclass

CONFIG_DIR = os.path.expanduser("~/.config/glance")
CACHE_DIR = os.path.expanduser("~/.cache/glance")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
CALIBRATION_PATH = os.path.join(CONFIG_DIR, "calibration.json")
MODEL_PATH = os.path.join(CACHE_DIR, "face_landmarker.task")

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/face_landmarker.task"
)


@dataclass
class Config:
    scroll_step_lines: int = 3
    repeat_interval_s: float = 0.2
    pitch_threshold_deg: float = 10.0
    trigger_hold_frames: int = 3
    eyes_closed_hold_s: float = 1.5
    camera_index: int = 0
    show_preview: bool = True


def load_config() -> Config:
    if not os.path.exists(CONFIG_PATH):
        return Config()
    with open(CONFIG_PATH) as f:
        data = json.load(f)
    return Config(**{**asdict(Config()), **data})


def save_config(config: Config) -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(asdict(config), f, indent=2)


def load_calibration() -> dict | None:
    if not os.path.exists(CALIBRATION_PATH):
        return None
    with open(CALIBRATION_PATH) as f:
        return json.load(f)


def save_calibration(data: dict) -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CALIBRATION_PATH, "w") as f:
        json.dump(data, f, indent=2)


def ensure_model_downloaded() -> str:
    if os.path.exists(MODEL_PATH):
        return MODEL_PATH

    import urllib.request

    os.makedirs(CACHE_DIR, exist_ok=True)
    print(f"Downloading face landmark model to {MODEL_PATH} ...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("Model downloaded.")
    return MODEL_PATH
