"""
Use Case 1 + 2 - Hand & Gesture Detection + Air Signature Capture.
Design: docs/use-case-01-design.md
"""

import json
import time
import cv2
import numpy as np

from .frame_source import FrameSource
from .hand_detection import HandDetector, landmarks_to_pixels, HAND_CONNECTIONS, INDEX_TIP
from .gesture_classifier import classify
from .signature_capture import SignatureCapture
from .signature_processors import IdentityProcessor, SmoothProcessor, PathProcessor
from .signature_paint import LinePaint, SmoothPaint, BrushPaint, PaintStyle


def draw_landmarks(frame_bgr, landmarks_px: list, connections) -> None:
    """Draw hand skeleton on BGR frame."""
    if not landmarks_px or len(landmarks_px) < 21:
        return
    for connection in connections:
        i, j = connection
        if i < len(landmarks_px) and j < len(landmarks_px):
            pt1 = tuple(landmarks_px[i])
            pt2 = tuple(landmarks_px[j])
            cv2.line(frame_bgr, pt1, pt2, (0, 255, 0), 2)
    for pt in landmarks_px:
        cv2.circle(frame_bgr, pt, 4, (0, 255, 0), -1)


def draw_canvas_cursor(canvas_bgr: np.ndarray, index_tip_norm: tuple[float, float], is_pinching: bool) -> None:
    """Draw a cursor on the signature canvas at the index fingertip so the user can see where they will sign."""
    if index_tip_norm is None:
        return
    h, w = canvas_bgr.shape[:2]
    x = int(index_tip_norm[0] * w)
    y = int(index_tip_norm[1] * h)
    if not (0 <= x < w and 0 <= y < h):
        return
    # Outer circle (visible on white)
    color = (0, 180, 0) if is_pinching else (255, 120, 0)  # green when drawing, blue otherwise (BGR)
    cv2.circle(canvas_bgr, (x, y), 14, color, 2)
    cv2.circle(canvas_bgr, (x, y), 4, color, -1)


def draw_debug(frame_bgr, landmarks, hand_present: bool, gesture_label: str) -> None:
    """Draw debug info: landmark indices, thumb-index distance."""
    if not hand_present or not landmarks or len(landmarks) < 21:
        return
    h, w = frame_bgr.shape[:2]
    thumb = landmarks[4]
    index = landmarks[8]
    dist = ((thumb[0] - index[0]) ** 2 + (thumb[1] - index[1]) ** 2) ** 0.5
    cv2.putText(
        frame_bgr,
        f"pinch_dist={dist:.3f}",
        (10, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (255, 255, 0),
        1,
    )


def run(
    capture_processor: PathProcessor | None = None,
    paint_style: PaintStyle | None = None,
) -> None:
    """Run the hand gesture detection + signature capture demo."""
    source = FrameSource(device_index=0)
    detector = HandDetector(max_num_hands=1)
    signature = SignatureCapture()
    processors: list[PathProcessor] = [
        SmoothProcessor(window_size=5),
        IdentityProcessor(),
    ]
    proc_idx = 0
    processor = capture_processor or processors[proc_idx]
    paint_styles: list[PaintStyle] = [
        SmoothPaint(samples_per_segment=12),
        LinePaint(),
        BrushPaint(base_thickness=4),
    ]
    paint_idx = 0
    paint = paint_style or paint_styles[paint_idx]
    debug_mode = False

    try:
        while True:
            ret, frame_bgr = source.read_bgr()
            if not ret or frame_bgr is None:
                continue
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            h, w = frame_bgr.shape[:2]

            result = detector.process(frame_rgb)
            hand_present = result["hand_present"]
            landmarks = result["landmarks"]
            gesture_label = classify(hand_present, landmarks)

            # Use Case 2: while pinching, record index fingertip as pen tip
            if gesture_label == "pinch" and hand_present and landmarks and len(landmarks) > INDEX_TIP:
                index_tip = landmarks[INDEX_TIP]
                signature.add_point(index_tip[0], index_tip[1])
            else:
                signature.end_stroke()

            landmarks_px = landmarks_to_pixels(landmarks, w, h) if landmarks else []

            if hand_present and landmarks_px:
                draw_landmarks(frame_bgr, landmarks_px, HAND_CONNECTIONS)

            cv2.putText(
                frame_bgr,
                f"Gesture: {gesture_label}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
            )
            cv2.putText(
                frame_bgr,
                "q=quit d=debug c=clear s=save p=paint r=processor",
                (10, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (200, 200, 200),
                1,
            )

            if debug_mode and hand_present and landmarks:
                draw_debug(frame_bgr, landmarks, hand_present, gesture_label)

            # Signature canvas: raw path -> processor -> paint (decoupled, not 1:1)
            canvas = np.ones((h, w, 3), dtype=np.uint8) * 255
            raw_path = signature.get_path()
            processed_path = processor.process(raw_path)
            paint.draw(canvas, processed_path, color=(0, 0, 0), thickness=2)
            # Cursor on canvas: track index fingertip so user sees where they will sign
            if hand_present and landmarks and len(landmarks) > INDEX_TIP:
                index_tip = (landmarks[INDEX_TIP][0], landmarks[INDEX_TIP][1])
                draw_canvas_cursor(canvas, index_tip, gesture_label == "pinch")
            combined = np.hstack((frame_bgr, canvas))
            cv2.putText(
                combined,
                f"Signature | Paint:{paint.__class__.__name__} [p] Processor:{processor.__class__.__name__} [r]",
                (w + 10, 55),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (80, 80, 80),
                1,
            )

            cv2.imshow("AirSign - Hand & Gesture Detection", combined)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("d"):
                debug_mode = not debug_mode
            elif key == ord("p"):
                paint_idx = (paint_idx + 1) % len(paint_styles)
                paint = paint_styles[paint_idx]
                print(f"Paint: {paint.__class__.__name__}")
            elif key == ord("r"):
                proc_idx = (proc_idx + 1) % len(processors)
                processor = processors[proc_idx]
                print(f"Processor: {processor.__class__.__name__}")
            elif key == ord("c"):
                signature.clear()
            elif key == ord("s"):
                if signature.has_content():
                    ts = int(time.time())
                    img_path = f"signature_{ts}.png"
                    cv2.imwrite(img_path, canvas)
                    path_data = signature.get_path()
                    json_path = f"signature_{ts}.json"
                    with open(json_path, "w") as f:
                        json.dump(path_data, f, indent=2)
                    print(f"Saved {img_path} and {json_path}")
                else:
                    print("No signature to save")
    finally:
        source.release()
        detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run()
