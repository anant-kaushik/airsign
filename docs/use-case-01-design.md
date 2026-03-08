# Use Case 1 – Hand & Gesture Detection: Design

This document describes the detailed design for Use Case 1. It is derived from the requirements in `airsign-use-case-01-hand-gestures.md` and the high-level architecture in `high-level-system-design.md`.

---

## 1. Scope of Use Case 1

Use Case 1 covers:

- **Input**: Camera frames.
- **Output**: Per-frame hand presence, hand landmarks, and a gesture label.
- **Display**: User sees the camera feed, hand skeleton, and gesture label in real time.

It does **not** cover signature capture or any downstream logic beyond gesture classification.

---

## 2. Mapping to High-Level Architecture

Use Case 1 uses the following components from the high-level design:

| High-level component | Use Case 1 implementation |
|----------------------|----------------------------|
| Frame Source | Camera capture + frame preprocessing |
| Hand Detection & Landmarks | MediaPipe Hands model |
| Downstream Consumer | Gesture classifier (rule-based) |
| Display | OpenCV window with overlays |

---

## 3. Component Design

### 3.1 Frame Source

**Responsibility**: Acquire frames from the camera at the target rate and prepare them for the hand detector.

**Input**:
- Camera device (default webcam, device index 0).
- Optional: target resolution (e.g., 640×480) for performance.

**Output**:
- Per call: one frame (image) in the format expected by the hand detector (e.g., RGB).
- If the camera is unavailable or a frame cannot be read: return an error or empty result; do not pass invalid data downstream.

**Design decisions**:
- Mirror the frame horizontally so the user sees a “selfie” view (more natural for hand interaction).
- Use the same resolution for all frames unless a resize is needed for performance; avoid changing resolution mid-session to keep landmark coordinates consistent.

**Failure handling**:
- If the camera cannot be opened at startup: report a clear error and exit gracefully.
- If a single frame read fails: skip that frame, do not crash; the next frame will be processed.

---

### 3.2 Hand Detection & Landmarks

**Responsibility**: For each frame, detect whether a hand is present and, if so, output a fixed set of landmarks in image coordinates.

**Input**:
- A single frame (image) from the frame source, in the format expected by the model (e.g., RGB).

**Output** (per frame):
- **hand_present**: Boolean.
- **landmarks**: If hand_present is true, a list of 21 landmark positions. Each landmark has:
  - **x**: Horizontal position (0–1 normalized, or pixel x).
  - **y**: Vertical position (0–1 normalized, or pixel y).
  - **z**: Optional depth (relative to wrist); used only if needed for gesture rules.
- **handedness**: Optional; left or right hand.
- If hand_present is false: landmarks and handedness are absent or null.

**Model choice**: MediaPipe Hands.

- Provides 21 landmarks per hand with a consistent indexing scheme.
- Runs locally on CPU (or GPU if available).
- Well-tested and suitable for accuracy-focused PoC.

**Landmark schema (MediaPipe Hands, 21 points)**:

The design assumes the following landmark roles (index numbers may vary by library; this is the conceptual mapping):

| Role | Purpose |
|------|---------|
| Wrist | Reference point; palm base |
| Thumb: CMC, IP, tip | Thumb joint and tip |
| Index: MCP, PIP, DIP, tip | Index finger joints and tip |
| Middle: MCP, PIP, DIP, tip | Middle finger joints and tip |
| Ring: MCP, PIP, DIP, tip | Ring finger joints and tip |
| Pinky: MCP, PIP, DIP, tip | Pinky joints and tip |

**Key landmarks for gesture rules**:
- Thumb tip: used for pinch, thumbs up.
- Index tip: used for pinch, pointing.
- Finger tip vs. PIP (proximal interphalangeal): used to infer extended vs. curled.

**Multi-hand handling**: If multiple hands are detected, use only the first detected hand for this PoC. The gesture classifier receives landmarks for the single hand only.

**Failure handling**:
- If the model fails internally (e.g., unexpected input): return hand_present = false and no landmarks.
- Do not crash; the next frame will be processed.

---

### 3.3 Gesture Classifier

**Responsibility**: Take hand landmarks and output a gesture label.

**Input**:
- **hand_present**: Boolean.
- **landmarks**: List of 21 landmarks (or equivalent) if hand_present is true.

**Output** (per frame):
- **gesture_label**: One of:
  - `open_palm`
  - `fist`
  - `pointing`
  - `pinch`
  - `thumbs_up`
  - `unknown` (hand present but pose does not match any gesture)
  - `no_hand` (no hand detected)

**Design approach**: Rule-based.

- Use landmark positions and distances to infer gesture.
- No additional ML model; all logic is deterministic rules derived from landmark geometry.
- Rules are easy to tune (thresholds, distances) to improve accuracy.

**Gesture rules (conceptual)**:

1. **no_hand**
   - If hand_present is false.

2. **pinch**
   - If hand_present is true and the distance between thumb tip and index tip is below a threshold (e.g., normalized distance < 0.05).

3. **pointing**
   - If hand_present is true and:
     - Index finger is extended (index tip is farther from wrist than index PIP).
     - Thumb, middle, ring, pinky are curled (tips closer to palm than their PIPs).

4. **thumbs_up**
   - If hand_present is true and:
     - Thumb is extended upward (thumb tip y < wrist y).
     - Other fingers are curled.

5. **open_palm**
   - If hand_present is true and:
     - All five fingers are extended (each tip farther from wrist than its PIP).

6. **fist**
   - If hand_present is true and:
     - All five fingers are curled (each tip closer to palm than its PIP).

7. **unknown**
   - If hand_present is true but none of the above rules match (e.g., ambiguous pose, partial hand).

**Rule order**: Check pinch first (most specific), then pointing, thumbs up, open palm, fist. Last: unknown.

**Tunable parameters**:
- Pinch distance threshold.
- “Extended” vs “curled” thresholds (e.g., tip-to-wrist vs PIP-to-wrist distance ratios).
- Tolerance for “all fingers” (e.g., 4 of 5 fingers extended may still count as open palm if one is borderline).

**Failure handling**:
- If landmarks are missing or malformed: return `unknown` or `no_hand`; do not crash.

---

### 3.4 Display & User Feedback

**Responsibility**: Show the user the camera feed and overlays so they can see hand detection and gesture recognition in real time.

**Input**:
- Current frame from the frame source.
- **hand_present**, **landmarks** from hand detection.
- **gesture_label** from the gesture classifier.
- Optional: debug flag (on/off).

**Output**:
- A single window that updates every frame (or at target FPS).
- Contents:
  - **Base**: Camera feed (mirrored).
  - **Overlay 1**: Hand skeleton (landmarks and connections) when hand_present is true.
  - **Overlay 2**: Gesture label (text) in a corner or above the hand.
  - **Debug mode (optional)**: When enabled, additional overlays such as:
    - Landmark indices.
    - Key distances (e.g., thumb–index distance for pinch).
    - Numeric values used in gesture rules.

**Layout**: Single window. No separate canvas for Use Case 1; the signature canvas is for Use Case 2.

**Controls**:
- **Quit**: User presses a key (e.g., `q`) to exit.
- **Debug toggle**: User presses a key (e.g., `d`) to toggle debug overlays.

**Failure handling**:
- If the window cannot be created: report an error and exit.
- If a frame cannot be displayed: skip and continue; do not crash.

---

## 4. Data Flow (Use Case 1)

```
Camera
   │
   ▼
Frame Source ──► frame (RGB image)
   │
   ▼
Hand Detection ──► hand_present, landmarks, handedness
   │
   ▼
Gesture Classifier ──► gesture_label
   │
   ▼
Display ◄── frame, landmarks, gesture_label
```

Each frame flows through the pipeline once. No buffering or batching for Use Case 1; processing is synchronous per frame.

---

## 5. Interface Contract (Conceptual)

The main entry point for Use Case 1 accepts a frame and returns a structured result. This contract is the “simple gesture API” from developer story D1.

**Input**: One frame (image).

**Output**:
- **hand_present**: Boolean.
- **landmarks**: List of (x, y) or (x, y, z) — or null/absent if no hand.
- **gesture_label**: String (one of the defined labels).

The display component is separate; it consumes this output and the original frame. The gesture classifier and hand detector do not depend on any display logic.

---

## 6. Key Design Decisions

| Decision | Reason |
|----------|--------|
| MediaPipe Hands for landmarks | Mature, accurate, local; 21 landmarks sufficient for rule-based gestures. |
| Rule-based gesture classifier | No extra ML; easy to tune and debug; aligns with PoC focus on accuracy. |
| Single hand only | Simplifies PoC; multi-hand can be added later. |
| Mirror frame for display | More natural for user; “selfie” view. |
| Debug mode optional | Supports developer story D2; can be disabled for cleaner demo. |
| Gesture order: pinch first | Pinch is most specific; avoid misclassifying pinch as open palm or pointing. |

---

## 7. Edge Cases and Failure Modes

| Scenario | Behavior |
|----------|----------|
| No hand in frame | hand_present = false, gesture_label = `no_hand`. |
| Hand partially visible | Hand detector may or may not detect; if detected, landmarks may be incomplete; gesture classifier returns `unknown` if rules cannot be applied. |
| Hand enters frame quickly | Normal processing; no special handling; may take 1–2 frames to stabilize. |
| Hand leaves frame quickly | Same; gesture_label switches to `no_hand` within 1–2 frames. |
| Camera disconnected mid-session | Frame source reports error; skip frame; do not crash. |
| Ambiguous pose (e.g., between fist and pinch) | Gesture classifier returns one of the two based on rule order; if neither matches, `unknown`. |
| Lighting change | Hand detector may still work; if quality degrades, may see more `unknown` or `no_hand`; no crash. |

---

## 8. Out of Scope for This Design

- Use Case 2 (signature capture).
- Multiple hands.
- Gesture history or temporal smoothing (e.g., smoothing labels across frames).
- Persistence or export of gesture events.
- Any network or cloud interaction.
