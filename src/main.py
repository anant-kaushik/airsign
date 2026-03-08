"""
Use Case 1 - Hand & Gesture Detection: Main loop and display.
Design: docs/use-case-01-design.md
"""

import cv2

from .frame_source import FrameSource
from .hand_detection import HandDetector, landmarks_to_pixels, HAND_CONNECTIONS
from .gesture_classifier import classify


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


def run() -> None:
    """Run the hand gesture detection demo."""
    source = FrameSource(device_index=0)
    detector = HandDetector(max_num_hands=1)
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
                "q=quit, d=debug",
                (10, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (200, 200, 200),
                1,
            )

            if debug_mode and hand_present and landmarks:
                draw_debug(frame_bgr, landmarks, hand_present, gesture_label)

            cv2.imshow("AirSign - Hand & Gesture Detection", frame_bgr)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("d"):
                debug_mode = not debug_mode
    finally:
        source.release()
        detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run()
