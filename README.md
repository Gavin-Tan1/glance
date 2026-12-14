# glance

Scroll your screen by tilting your head. For when you're too lazy to touch a mouse or keyboard but somehow not too lazy to nod at your webcam.

glance watches you through your webcam, tracks your head pitch with OpenCV and MediaPipe, and translates sustained tilts into scroll events. Tilt down, the page scrolls down. Tilt up, it scrolls up. Return to neutral and it stops. Hold your eyes closed for a bit if you want to pause it without quitting.

## How it works

- MediaPipe's Face Landmarker finds your face and eyes in each webcam frame.
- OpenCV's `solvePnP` estimates your head pitch from a handful of those landmarks.
- A short calibration step at startup records your neutral head position as a baseline.
- If your pitch strays far enough from that baseline for a few consecutive frames, glance starts scrolling, and keeps scrolling at a steady interval for as long as you hold the tilt.
- Closing your eyes for about a second and a half toggles pause/resume, confirmed with a short beep.
- Scroll events are sent through `ydotool`, since this was built and tested on Wayland, where the usual `pyautogui`-style tools don't work.

Eye/pupil gaze was part of the original idea, but it got cut: using gaze as a scroll trigger fights with just reading a page normally, since your eyes naturally move around the screen as you read. Head pose turned out to be the more reliable signal, so pupil tracking is parked as a possible future addition.

## Requirements

- Linux with a webcam
- Python 3.10+
- Wayland or X11 (either way, you'll need `ydotool` installed and its daemon running, see below)

## Setup

1. Clone the repo and create a virtual environment:

   ```
   git clone https://github.com/Gavin-Tan1/glance.git
   cd glance
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Install `ydotool` (package name varies by distro, `ydotool` on most, or build from source):

   ```
   sudo apt install ydotool   # Debian/Ubuntu
   ```

3. `ydotool` sends input through the `uinput` kernel interface, and `/dev/uinput` is root-only by default. Add yourself to the `input` group and add a udev rule so the device is group-writable:

   ```
   sudo usermod -aG input $USER   # log out and back in after this
   echo 'KERNEL=="uinput", GROUP="input", MODE="0660"' | sudo tee /etc/udev/rules.d/80-uinput.rules
   sudo udevadm control --reload-rules
   sudo udevadm trigger --name-match=uinput
   ```

   Then start the daemon:

   ```
   ydotoold &
   ```

   Note: on some `ydotool` builds, `ydotool wheel` doesn't exist. glance scrolls by sending arrow-key presses instead (`ydotool key down` / `ydotool key up`), which works just as well in practice.

4. The first time you run glance, it downloads MediaPipe's face landmark model (a few MB) to `~/.cache/glance/` and keeps it there for next time.

## Usage

```
python -m glance.main
```

On first run, it walks you through a short calibration: look straight at your screen for a couple of seconds while it records your neutral pitch. After that, a preview window shows your webcam feed with a bit of on-screen status.

While it's running:

- Tilt your head down and hold it to scroll down; tilt up to scroll up.
- Hold your eyes closed for ~1.5 seconds to pause or resume.
- Press `r` in the preview window to recenter your baseline if your posture's drifted.
- Press `q` in the preview window to quit.

Useful flags:

| Flag | What it does |
|---|---|
| `--camera-index N` | Use a different webcam device than the default. |
| `--no-preview` | Run without the debug preview window. |
| `--recalibrate` | Force a fresh calibration, ignoring any saved baseline. |
| `--dry-run` | Print scroll events to the terminal instead of actually sending them, handy for tuning without wrecking whatever you've got open. |

## Configuration

Settings like scroll step size, pitch threshold, and timing live in `~/.config/glance/config.json`, created with sensible defaults on first run. Your calibration baseline is saved alongside it in `calibration.json`.

## Known rough edges

- Plain-webcam head pose estimation drifts a bit over a long session. That's what the recenter key is for.
- Lighting matters. MediaPipe's face detection gets flakier in dim rooms.
- This has only been tested on Wayland with `ydotool`. X11 should work the same way since `ydotool` doesn't care which display server you're on, but it hasn't been specifically verified here.

## License

MIT, see [LICENSE](LICENSE).
