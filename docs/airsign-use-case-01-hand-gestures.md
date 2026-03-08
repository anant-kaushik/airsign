# AirSign – Hand & Gesture Detection (Use Case 1)

## 1. Stakeholders

- **Customer / End User**: A person sitting in front of a camera (for example, a laptop webcam) who wants to use their hand and simple gestures to interact or, later, to sign in the air.
- **Developer**: An engineer implementing and integrating the AirSign proof of concept into applications (desktop, web, or other).
- **Product / Demo Stakeholder (optional)**: A founder or product owner who wants a simple, visual demo that clearly shows “the system understands my hand and gestures”.

---

## 2. User Stories

### 2.1 Customer Stories

- **C1 – See what the system sees**
  - As a user sitting in front of my laptop,
  - I want the app to detect my hand in real time and show which gesture I am making,
  - so that I can understand and trust what the system is seeing before I use it for sensitive actions (like signing).

- **C2 – Clear visual feedback**
  - As a user,
  - I want to see my hand outlined or shown as a skeleton and to see a clear label such as “Pinch”, “Open palm”, or “Fist” on the screen,
  - so that I can easily adjust how I position and move my hand to get the desired response.

### 2.2 Developer Stories

- **D1 – Simple gesture API**
  - As a developer,
  - I want a simple function or module that takes a camera frame and returns whether a hand is present, the hand landmarks, and a gesture label,
  - so that I can reuse the same gesture logic in different user interfaces or applications.

- **D2 – Good debugging visibility**
  - As a developer,
  - I want a debug mode that overlays landmarks, gesture labels, and key distances or metrics on the video,
  - so that I can quickly understand misclassifications and tune thresholds.

- **D3 – Resilient behavior**
  - As a developer,
  - I want the system to behave predictably when there is no hand, only a partial hand, or a fast‑moving hand,
  - so that the rest of my application can rely on stable, well‑defined outputs.

### 2.3 Preview of Future Use Case (Signature Capture)

These stories are included only to guide future work and are not fully in scope for this document.

- **C3 – Sign in the air**
  - As a user,
  - I want to draw my signature in the air using my index fingertip as the tip of a virtual pen (for example, when I pinch),
  - so that I can sign without touching a screen or paper.

- **D4 – Signature path output**
  - As a developer,
  - I want a clean, time‑ordered list of two‑dimensional points representing the air signature,
  - so that I can store, display, or verify the signature independently of the camera implementation.

---

## 3. Acceptance Criteria (Use Case 1)

### 3.1 Customer-facing acceptance

- When the user places a hand in front of the webcam:
  - A live video window is visible.
  - A hand outline or skeleton appears over their hand within 200 milliseconds or less.
  - A gesture label (for example, “open_palm”, “pinch”, or “fist”) is visible in the window.
- When the user removes their hand from the camera view:
  - The label clearly indicates that no hand is detected (for example, “no_hand” or an equivalent “no hand” state) within 200 milliseconds or less.
- When the user switches between supported gestures under good conditions (good lighting, hand centered, clear pose):
  - The correct gesture label appears in at least 90 percent of such cases.

### 3.2 Developer-facing acceptance

- There is a clearly defined interface that:
  - Accepts a single video frame as input.
  - Returns whether a hand is present, the set of hand landmarks (or an indication that they are absent), and a gesture label.
- The gesture logic:
  - Does not depend on any specific way of displaying the frame (for example, it does not hard‑code an OpenCV window).
  - Can be imported and reused in other scripts or applications.
- A debug mode exists that:
  - When enabled, displays landmarks and gesture labels over the video.
  - Optionally displays numeric metrics that are used in classification (for example, distances between key points).
- In cases where there is no hand, only a partial hand, or a fast‑moving hand:
  - The system does not crash.
  - The gesture label is always one of: a valid gesture, an “unknown” state, or a “no hand” state.

---

## 4. Functional Requirements (Use Case 1)

### 4.1 Camera and display

- The system uses the default webcam as the input device.
- The target frame rate is between 15 and 30 frames per second under normal conditions.
- A real‑time video window is shown to the user.
- The user can exit the application using a keyboard shortcut (for example, a specific key such as “q”).
- Optionally, the user can toggle debug overlays using another key (for example, a key such as “d”).

### 4.2 Hand detection and landmarks

- The system uses a hand‑tracking model to:
  - Detect at least one human hand in a frame when a hand is present.
  - Output a fixed set of landmarks for that hand (for example, landmarks for fingertips, joints, and palm).
- The system supports both left and right hands.
- For this proof of concept:
  - If multiple hands are present, it is acceptable to process only the first detected hand.

### 4.3 Gesture recognition

- The minimum set of supported gestures includes:
  - An open palm.
  - A fist.
  - A pointing pose (index finger extended, other fingers curled).
  - A pinch pose (thumb and index fingertip close together).
  - A thumbs‑up pose.
- For each frame, the classifier produces one of the following:
  - A gesture label from the supported list.
  - An “unknown” label when the pose does not clearly match any supported gesture.
  - A “no hand” label when no hand is detected.
- The classifier may use rule‑based logic derived from hand landmarks, such as:
  - Relative positions of finger joints to infer whether a finger is extended or curled.
  - Distances between key landmarks to infer a pinch.

---

## 5. Non‑functional Requirements

- **Performance**
  - The system maintains at least 15 frames per second on a typical laptop under normal conditions.
- **Latency**
  - Changes in hand presence and gesture are reflected in the output label within 200 milliseconds.
- **Robustness**
  - The system does not crash if:
    - The camera is temporarily unavailable or a frame cannot be read.
    - The hand leaves or enters the frame quickly.
    - Lighting conditions change moderately.
- **Simplicity for proof of concept**
  - The implementation favors a small, readable design over advanced optimization.
  - Gesture rules are easy to understand and adjust.

---

## 6. Out of Scope (for now)

- Interaction with more than one user or coordinated gestures across multiple hands.
- Persistent user identity or signature verification logic.
- Any backend or server‑side processing; the proof of concept is local only.

