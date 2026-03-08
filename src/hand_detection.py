"""
Hand Detection & Landmarks - MediaPipe Tasks (HandLandmarker).
Design: docs/use-case-01-design.md § 3.2
Uses MediaPipe Tasks API (mediapipe >= 0.10.31).
"""

import os
import urllib.request
import numpy as np

# MediaPipe Hands landmark indices (21 points)
WRIST = 0
THUMB_TIP = 4
INDEX_PIP = 6
INDEX_TIP = 8
MIDDLE_PIP = 10
MIDDLE_TIP = 12
RING_PIP = 14
RING_TIP = 16
PINKY_PIP = 18
PINKY_TIP = 20

# Hand skeleton connections for drawing (standard MediaPipe topology)
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (0, 9), (9, 10), (10, 11), (11, 12),
    (0, 13), (13, 14), (14, 15), (15, 16),
    (0, 17), (17, 18), (18, 19), (19, 20),
    (5, 9), (9, 13), (13, 17),
]

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"


def _get_model_path() -> str:
    """Return path to hand_landmarker.task, downloading if needed."""
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    model_dir = os.path.join(base, "models")
    model_path = os.path.join(model_dir, "hand_landmarker.task")
    if not os.path.exists(model_path):
        os.makedirs(model_dir, exist_ok=True)
        print("Downloading hand_landmarker.task...")
        urllib.request.urlretrieve(MODEL_URL, model_path)
        print("Download complete.")
    return model_path


class HandDetector:
    """Detects hands and returns landmarks using MediaPipe Tasks HandLandmarker."""

    def __init__(
        self,
        max_num_hands: int = 1,
        min_hand_detection_confidence: float = 0.5,
        min_hand_presence_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ):
        import mediapipe as mp
        if not hasattr(mp, "tasks"):
            raise RuntimeError(
                "MediaPipe Tasks API not found. Install mediapipe>=0.10.31: pip install 'mediapipe>=0.10.31'"
            )
        model_path = _get_model_path()
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=RunningMode.VIDEO,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_hand_detection_confidence,
            min_hand_presence_confidence=min_hand_presence_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._landmarker = HandLandmarker.create_from_options(options)
        self._frame_count = 0

    def process(self, frame_rgb: np.ndarray) -> dict:
        """
        Process one frame. Frame must be RGB (H, W, 3), numpy uint8.
        Returns: {
            "hand_present": bool,
            "landmarks": list of (x, y, z) or None,
            "handedness": "left" | "right" | None,
        }
        """
        if frame_rgb is None or frame_rgb.size == 0:
            return {"hand_present": False, "landmarks": None, "handedness": None}
        try:
            import mediapipe as mp
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
            timestamp_ms = self._frame_count * 33  # ~30 FPS
            self._frame_count += 1
            result = self._landmarker.detect_for_video(mp_image, timestamp_ms)
        except Exception:
            return {"hand_present": False, "landmarks": None, "handedness": None}
        if not result.hand_landmarks:
            return {"hand_present": False, "landmarks": None, "handedness": None}
        hand_landmarks = result.hand_landmarks[0]
        landmarks = [(lm.x, lm.y, lm.z) for lm in hand_landmarks]
        handedness = None
        if result.handedness:
            handedness = "left" if result.handedness[0][0].category_name == "Left" else "right"
        return {"hand_present": True, "landmarks": landmarks, "handedness": handedness}

    def close(self) -> None:
        if hasattr(self._landmarker, "close"):
            self._landmarker.close()


def landmarks_to_pixels(landmarks: list, width: int, height: int) -> list[tuple[int, int]]:
    """Convert normalized (x,y,z) landmarks to pixel (x,y) for drawing."""
    if not landmarks:
        return []
    return [(int(lm[0] * width), int(lm[1] * height)) for lm in landmarks]
