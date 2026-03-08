# AirSign

Proof-of-concept for **hand and gesture detection** from a webcam. Detects your hand in real time, tracks 21 landmarks, and classifies gestures (open palm, fist, pinch, pointing, thumbs up). Designed as the foundation for air signature capture (Use Case 2).

![AirSign implementation demo](docs/implementation-demo.png)

## Requirements

- Python 3.9+
- Webcam (built-in or USB)
- macOS (initial PoC target)

## Setup

### With Conda

```bash
conda activate your_env
pip install opencv-python mediapipe numpy
```

Or if `pip` is not found:

```bash
conda install pip
pip install opencv-python mediapipe numpy
```

### With pip only

```bash
pip install -r requirements.txt
```

**Note:** MediaPipe 0.10.31+ is required (uses the Tasks API). On first run, the hand landmark model (~3 MB) is downloaded into `models/`.

## Run

```bash
python run.py
```

## Controls

| Key | Action |
|-----|--------|
| `q` | Quit |
| `d` | Toggle debug mode (shows pinch distance) |
| `c` | Clear signature |
| `s` | Save signature (PNG + JSON) |
| `p` | Cycle paint style (smooth, line, brush) |
| `r` | Cycle capture processor (smooth, raw) |

## Gestures

| Gesture | Description |
|---------|-------------|
| **open_palm** | All fingers extended |
| **fist** | All fingers curled |
| **pointing** | Index extended, others curled |
| **pinch** | Thumb and index tip close together |
| **thumbs_up** | Thumb up, others curled |

## Project Structure

```
AirSign/
├── docs/           # Requirements and design documents
├── src/            # Source code
│   ├── frame_source.py
│   ├── hand_detection.py
│   ├── gesture_classifier.py
│   ├── signature_capture.py    # Raw point collection
│   ├── signature_processors.py # Path processors (smooth, resample)
│   ├── signature_paint.py      # Paint styles (line, smooth, brush)
│   └── main.py
├── models/         # Downloaded MediaPipe model (created on first run)
├── run.py          # Entry point
└── requirements.txt
```

## Documentation

- `docs/airsign-use-case-01-hand-gestures.md` – Requirements and user stories
- `docs/high-level-system-design.md` – System architecture and technology choices
- `docs/use-case-01-design.md` – Component design for hand and gesture detection

## License

MIT
