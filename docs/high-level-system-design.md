# AirSign – High-Level System Design

## 1. Design Scope

This document describes the high-level system for **local hand detection** from a camera. The user’s hand is the only input; all processing runs on the user’s device. No video or biometric data is sent to any server.

### 1.1 PoC Priorities

For this proof of concept, **accuracy and precision** of hand detection and gesture recognition are the primary goals. **Distribution** (e.g., browser deployment, multi-platform support, ease of sharing) is secondary. The design and technology choices favor getting the detection and classification right over making the system easy to deploy or run in many environments.

---

## 2. System Context

### 2.1 Input

- **Camera**: A single video source (e.g., built-in laptop webcam or external USB camera).
- **User**: One person in front of the camera, whose hand is visible in the frame.
- **Environment**: Local device only; no network or cloud dependency for detection.

### 2.2 Output (Conceptual)

- **Per frame**: Whether a hand is present, where it is, and (in later use cases) what gesture it is making or what path the “pen tip” is drawing.
- **Display**: A real-time window showing the camera feed and any overlays (skeleton, labels, or drawing canvas) so the user gets immediate feedback.

### 2.3 Out of Scope for This Design

- Remote or cloud processing.
- Multi-camera or multi-user coordination.
- Storing or transmitting video or biometric data.

---

## 3. High-Level Architecture

The system is organized into a small number of logical blocks. Data flows in one direction: from the camera through detection (and optionally gesture/signature logic) to the user-facing display.

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐     ┌──────────────┐
│   Camera    │────▶│  Frame capture   │────▶│  Hand detection │────▶│  Downstream  │
│   (input)   │     │  & preprocessing │     │  & landmarks    │     │  consumers   │
└─────────────┘     └──────────────────┘     └─────────────────┘     └──────────────┘
                                                                             │
                                                                             ▼
                                                                    ┌──────────────┐
                                                                    │   Display    │
                                                                    │  (feedback)  │
                                                                    └──────────────┘
```

- **Camera**: Physical or virtual device producing a continuous stream of images.
- **Frame capture & preprocessing**: Acquires one frame at a time, optionally resizes or normalizes it (e.g., resolution, color format) for the next stage. Runs locally on the device.
- **Hand detection & landmarks**: Consumes each frame and produces structured hand data (e.g., “hand present yes/no”, list of landmark positions). This is the core “detect hand locally” component. It runs entirely on the user’s machine.
- **Downstream consumers**: Use the hand/landmark output to drive behavior. Examples: gesture classifier (open palm, pinch, etc.), or signature capture (index fingertip path). These also run locally.
- **Display**: Renders the camera feed and any overlays (skeleton, labels, signature canvas) so the user sees what the system is doing. Runs locally.

---

## 4. Main Components

### 4.1 Frame Source

- **Responsibility**: Provide a steady stream of image frames from the camera at a target rate (e.g., 15–30 FPS).
- **Input**: Camera device (selected once at startup, e.g., default webcam).
- **Output**: Sequence of frames (e.g., color images in a format suitable for the hand detector).
- **Failure handling**: If the camera is unavailable or a frame cannot be read, the system should report an error or skip that frame without crashing; no frame should be sent to detection in that case.

### 4.2 Hand Detection & Landmarks

- **Responsibility**: For each frame, decide if a hand is visible and, if so, output a set of hand landmarks (e.g., fingertips, joints, palm) in image coordinates.
- **Input**: A single frame (image) from the frame source.
- **Output**: A structured result per frame, for example:
  - A flag or equivalent: “hand present” or “no hand”.
  - If a hand is present: a list of landmark positions (e.g., 2D x,y per landmark), and optionally handedness (left/right).
- **Assumption**: A hand-tracking model (e.g., a lightweight, local model) is used. The model runs on the same device as the camera; no video is sent off-device.
- **Scope**: This component does **not** assign a semantic gesture label (e.g., “pinch” or “open palm”); that is left to a downstream consumer (e.g., gesture classifier).

### 4.3 Downstream Consumers (Gesture, Signature, etc.)

- **Responsibility**: Use the hand/landmark output to produce higher-level information or actions.
- **Examples**:
  - **Gesture classifier**: Takes landmarks and returns a gesture label (open palm, fist, pinch, etc.) for the current frame.
  - **Signature capture**: Uses a subset of landmarks (e.g., index fingertip) and a “pen down” condition (e.g., pinch) to produce a time-ordered list of 2D points representing an air signature.
- **Input**: The same per-frame hand result (hand present, landmarks) produced by the hand-detection component.
- **Output**: Depends on the use case (e.g., gesture label, list of points). All consumed and produced locally.

### 4.4 Display & User Feedback

- **Responsibility**: Show the user the live camera feed and any overlays so they can see that their hand is detected and how the system is interpreting it.
- **Input**: The current frame and the outputs of hand detection (and optionally downstream consumers, e.g., gesture label, signature path).
- **Output**: A real-time window (or equivalent) that updates every frame (or at a target rate), with:
  - The camera image.
  - Optional overlay: hand skeleton/landmarks.
  - Optional overlay: gesture label, debug info, or signature stroke.
- **Control**: The user can close the window or use keyboard shortcuts (e.g., quit, toggle debug) to control the application. All interaction is local.

---

## 5. Data Flow (Summary)

1. **Camera** → produces a continuous stream of raw frames.
2. **Frame capture / preprocessing** → delivers one frame at a time in the right format; handles camera errors.
3. **Hand detection & landmarks** → for each frame, outputs “hand present” and, if present, landmark positions. All processing is local.
4. **Downstream consumers** → use that output to compute gestures, signature path, etc., still locally.
5. **Display** → combines the current frame and all overlays into a single view for the user.

No component sends camera or hand data off the device; the entire pipeline is local.

---

## 6. Deployment and Runtime

- **Where it runs**: On the user’s own machine (e.g., laptop or desktop).
- **Dependencies**: A working camera, a supported operating system (e.g., macOS for the initial PoC), and libraries/drivers for camera access and for the hand-detection model. No mandatory network connection for detection.
- **Privacy**: Video and hand data stay on the device; the design does not include uploading them to any service.

---

## 7. Future Extensions (Not Part of Current Design)

- Replacing or augmenting the camera with another input (e.g., depth sensor).
- Sending only **derived** data (e.g., gesture events or a signature hash) to a server for verification, while keeping raw video and landmarks local.
- Running hand detection in a browser (e.g., via a web-based stack) while keeping the same high-level flow: camera → frame → local hand detection → downstream consumers → display.

If you want to go deeper next, we can add a one-page “Hand detection & landmarks” sub-design (inputs, outputs, and model choice) without writing code.

---

## 8. Technology and Language Choice

### 8.1 Recommendation: Python

**Use Python** for the PoC and for the first implementation of the pipeline described above.

### 8.2 Why Python (Accuracy and Precision First)

- **Best fit for accuracy and precision**
  - **MediaPipe Hands** (Python) is a mature, well-tested model for hand detection and 21 landmarks. It offers strong accuracy out of the box and runs locally, so you can iterate on gesture rules and thresholds without sacrificing quality.
  - **OpenCV** (Python) gives reliable camera capture and frame handling, reducing artifacts or timing issues that could degrade detection quality.
  - Python makes it easy to experiment with different landmark-based rules, distances, and thresholds to improve gesture precision. You can log, visualize, and tune without rewriting low-level code.

- **Ecosystem for vision and ML**
  - Python has strong support for other local ML/vision libraries if you need to swap or compare models (e.g., different hand or pose estimators) to improve accuracy.
  - Dependencies can be pinned for reproducible runs, so results stay consistent as you refine the system.

- **Speed of development (in service of accuracy)**
  - Fast iteration on gesture rules and thresholds helps you reach the target accuracy (e.g., ≥ 90% correct gesture labels under good conditions) sooner.
  - Distribution (browser, mobile, multi-platform) is not a PoC goal; a local Python script is sufficient and keeps the focus on detection quality.

### 8.3 Alternatives (Lower Priority for PoC)

Distribution-focused options are deferred until accuracy and precision are validated:

- **JavaScript / TypeScript (browser)** – Revisit when the product must run in the browser with no local install. MediaPipe has a JavaScript API; browser-based hand detection can differ slightly from the Python pipeline, so accuracy should be re-validated.
- **C++ or Rust** – Revisit when you need maximum performance or embedding; not relevant for PoC accuracy tuning.
- **Swift (native macOS/iOS)** – Revisit when the target is a native Apple app; a different ecosystem and model stack may require re-tuning for accuracy.

### 8.4 Summary

For the current design, **Python with OpenCV and MediaPipe** is the recommended stack because it best supports the PoC priority: **accuracy and precision** of hand detection and gesture recognition. Distribution is secondary and can be addressed after the system meets the target quality bar.
