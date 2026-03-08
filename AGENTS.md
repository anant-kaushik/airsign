# AGENTS.md – AI Agent Guidance for AirSign

This file provides context for AI agents (e.g., Cursor) working on the AirSign codebase.

---

## Project Overview

**AirSign** is a proof-of-concept for hand and gesture detection from a webcam. The goal is to eventually support **air signature capture** (index finger as pen tip when pinching). Currently implemented:

- **Use Case 1**: Hand detection + gesture classification (open palm, fist, pinch, pointing, thumbs up)
- **Use Case 2** (future): Signature capture when pinch is active

**PoC priority**: Accuracy and precision of hand/gesture detection over distribution (browser, multi-platform).

---

## Tech Stack

- **Language**: Python 3.9+
- **Libraries**: OpenCV (camera, display), MediaPipe Tasks (hand landmarks), NumPy
- **MediaPipe**: Requires 0.10.31+ (Tasks API). The old `mp.solutions.hands` API was removed. Uses `mp.tasks.vision.HandLandmarker` with a downloaded `.task` model.
- **Dependencies**: Install via conda + pip (see README). User prefers conda.

---

## Project Structure

```
AirSign/
├── docs/                    # Design and requirements (no code)
│   ├── airsign-use-case-01-hand-gestures.md   # Requirements, user stories
│   ├── high-level-system-design.md            # Architecture, tech choices
│   └── use-case-01-design.md                 # Component design for UC1
├── src/
│   ├── frame_source.py       # Camera capture, mirroring
│   ├── hand_detection.py     # MediaPipe HandLandmarker wrapper
│   ├── gesture_classifier.py # Rule-based gesture classification
│   ├── signature_capture.py  # Raw point collection (no draw)
│   ├── signature_processors.py # Path processors (smooth, identity, resample)
│   ├── signature_paint.py    # Paint styles (line, smooth, brush)
│   └── main.py               # Main loop, display, pipeline
├── models/                  # MediaPipe model (auto-downloaded on first run)
├── run.py                   # Entry point
├── requirements.txt
└── README.md
```

---

## Conventions for Agents

1. **Docs are authoritative**  
   When changing behavior, check `docs/use-case-01-design.md` and `docs/airsign-use-case-01-hand-gestures.md` for requirements and acceptance criteria.

2. **No code in docs**  
   `docs/` contains requirements and design only. Do not add code blocks to design docs.

3. **Modular pipeline**  
   - `frame_source` → `hand_detection` → `gesture_classifier` → display  
   - The gesture classifier and hand detector are UI-agnostic. Do not add OpenCV/window logic inside them.

4. **Signature pipeline (decoupled)**
   - Raw points from `SignatureCapture` → `PathProcessor.process()` → `PaintStyle.draw()`
   - Capture, processing, and painting are separate. Add new processors in `signature_processors.py`, new paint styles in `signature_paint.py`.

5. **Gesture classifier**  
   - Rule-based (no extra ML). Logic lives in `gesture_classifier.py`.  
   - Pinch threshold is 0.06 (2D distance thumb–index). Tunable in `classify()`.

6. **MediaPipe model**  
   - `hand_landmarker.task` is downloaded to `models/` on first run. Do not hardcode model URLs elsewhere.

7. **Landmark indices**  
   - Defined in `hand_detection.py` (WRIST, THUMB_TIP, INDEX_TIP, etc.). Use these constants when working with landmarks.

8. **Testing**  
   - No automated tests yet. Run manually: `python run.py`.

---

## Common Tasks

| Task | Where to look |
|------|----------------|
| Add a new gesture | `src/gesture_classifier.py` – add rule, update `classify()` |
| Tune pinch sensitivity | `src/gesture_classifier.py` – `pinch_threshold` in `classify()` |
| Add capture processor | `src/signature_processors.py` – implement `PathProcessor.process()` |
| Add paint style | `src/signature_paint.py` – implement `PaintStyle.draw()` |
| Change hand detection params | `src/hand_detection.py` – `HandDetector.__init__` |
| Add display overlay | `src/main.py` – `draw_*` functions, main loop |
| Update requirements | `requirements.txt`, `README.md` |

---

## Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/) format:

| Prefix | Use for |
|--------|---------|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation only |
| `refactor:` | Code change that neither fixes a bug nor adds a feature |
| `chore:` | Build, tooling, or maintenance |
| `style:` | Formatting, whitespace, etc. |

**Format**: `type: short description` (lowercase, no period at end)

Examples:
- `feat: add pinch gesture for signature capture`
- `fix: correct thumb-index distance for pinch at different depths`
- `docs: update AGENTS.md with commit conventions`
- `refactor: extract gesture rules into separate functions`

---

## Out of Scope (for now)

- Browser / web deployment
- Multiple hands
- Signature capture (Use Case 2) – not yet implemented
- Backend, cloud, or persistence
