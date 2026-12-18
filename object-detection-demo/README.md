# YOLO26n lighter detection

The PC webcam demo, debug windows and Unity bridge share the checkpoint selected in `detector_config.py`. See [LIGHTER_DEBUG.md](LIGHTER_DEBUG.md) for the PC and PICO launchers.

## Setup

```bash
cd object-detection-demo
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

## Run

```bash
python detect_webcam.py
```

- Loads the active single-class lighter detector. The console prints the checkpoint path.
- A window shows live detections (boxes + confidence + FPS).
- The terminal prints detected objects every frame.
- Press `q` in the video window to quit.

If the wrong camera opens, edit `cv2.VideoCapture(0)` in `detect_webcam.py` to `1` or `2`.

## Train V9 with the local V6 and modern datasets

Use the project root and the GPU environment. The scripts expect the original V6 training directory and the screened Khnh snapshot. Preparation and training each require a fresh output directory. Existing runs are preserved.

```powershell
.\object-detection-demo\.venv-gpu\Scripts\python.exe Tools/train_lighter_v9.py prepare
.\object-detection-demo\.venv-gpu\Scripts\python.exe Tools/train_lighter_v9.py train
.\object-detection-demo\.venv-gpu\Scripts\python.exe Tools/report_lighter_v9.py evaluate
.\object-detection-demo\.venv-gpu\Scripts\python.exe Tools/report_lighter_v9.py deployed
.\object-detection-demo\.venv-gpu\Scripts\python.exe Tools/report_lighter_v9.py report
```
