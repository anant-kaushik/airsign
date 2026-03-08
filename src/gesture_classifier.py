"""
Gesture Classifier - Rule-based gesture recognition from hand landmarks.
Design: docs/use-case-01-design.md § 3.3
"""

import math
from .hand_detection import (
    WRIST,
    THUMB_TIP,
    INDEX_PIP,
    INDEX_TIP,
    MIDDLE_PIP,
    MIDDLE_TIP,
    RING_PIP,
    RING_TIP,
    PINKY_PIP,
    PINKY_TIP,
)


def _dist(a: tuple, b: tuple) -> float:
    """Euclidean distance between two (x, y) or (x, y, z) points."""
    return math.sqrt(sum((ax - bx) ** 2 for ax, bx in zip(a[:2], b[:2])))


def _finger_extended(landmarks: list, tip_idx: int, pip_idx: int, wrist_idx: int = WRIST) -> bool:
    """True if finger tip is farther from wrist than PIP (finger extended)."""
    tip = landmarks[tip_idx]
    pip = landmarks[pip_idx]
    wrist = landmarks[wrist_idx]
    return _dist(tip, wrist) > _dist(pip, wrist)


def _finger_curled(landmarks: list, tip_idx: int, pip_idx: int, wrist_idx: int = WRIST) -> bool:
    """True if finger tip is closer to wrist than PIP (finger curled)."""
    return not _finger_extended(landmarks, tip_idx, pip_idx, wrist_idx)


def _thumb_extended_up(landmarks: list) -> bool:
    """True if thumb tip is above wrist (smaller y = up in image coords)."""
    return landmarks[THUMB_TIP][1] < landmarks[WRIST][1]


def _all_fingers_extended(landmarks: list) -> bool:
    thumb = _finger_extended(landmarks, THUMB_TIP, 2, WRIST)
    index = _finger_extended(landmarks, INDEX_TIP, INDEX_PIP, WRIST)
    middle = _finger_extended(landmarks, MIDDLE_TIP, MIDDLE_PIP, WRIST)
    ring = _finger_extended(landmarks, RING_TIP, RING_PIP, WRIST)
    pinky = _finger_extended(landmarks, PINKY_TIP, PINKY_PIP, WRIST)
    return thumb and index and middle and ring and pinky


def _all_fingers_curled(landmarks: list) -> bool:
    thumb = _finger_curled(landmarks, THUMB_TIP, 2, WRIST)
    index = _finger_curled(landmarks, INDEX_TIP, INDEX_PIP, WRIST)
    middle = _finger_curled(landmarks, MIDDLE_TIP, MIDDLE_PIP, WRIST)
    ring = _finger_curled(landmarks, RING_TIP, RING_PIP, WRIST)
    pinky = _finger_curled(landmarks, PINKY_TIP, PINKY_PIP, WRIST)
    return thumb and index and middle and ring and pinky


def _index_extended_others_curled(landmarks: list) -> bool:
    index_ext = _finger_extended(landmarks, INDEX_TIP, INDEX_PIP, WRIST)
    thumb_curl = _finger_curled(landmarks, THUMB_TIP, 2, WRIST)
    middle_curl = _finger_curled(landmarks, MIDDLE_TIP, MIDDLE_PIP, WRIST)
    ring_curl = _finger_curled(landmarks, RING_TIP, RING_PIP, WRIST)
    pinky_curl = _finger_curled(landmarks, PINKY_TIP, PINKY_PIP, WRIST)
    return index_ext and thumb_curl and middle_curl and ring_curl and pinky_curl


def _thumb_up_others_curled(landmarks: list) -> bool:
    thumb_up = _thumb_extended_up(landmarks)
    index_curl = _finger_curled(landmarks, INDEX_TIP, INDEX_PIP, WRIST)
    middle_curl = _finger_curled(landmarks, MIDDLE_TIP, MIDDLE_PIP, WRIST)
    ring_curl = _finger_curled(landmarks, RING_TIP, RING_PIP, WRIST)
    pinky_curl = _finger_curled(landmarks, PINKY_TIP, PINKY_PIP, WRIST)
    return thumb_up and index_curl and middle_curl and ring_curl and pinky_curl


def classify(hand_present: bool, landmarks: list | None, pinch_threshold: float = 0.06) -> str:
    """
    Classify gesture from hand detection result.
    Returns one of: open_palm, fist, pointing, pinch, thumbs_up, unknown, no_hand.
    """
    if not hand_present or not landmarks or len(landmarks) < 21:
        return "no_hand"
    try:
        thumb_tip = landmarks[THUMB_TIP]
        index_tip = landmarks[INDEX_TIP]
        pinch_dist = _dist(thumb_tip, index_tip)
        if pinch_dist < pinch_threshold:
            return "pinch"
        if _index_extended_others_curled(landmarks):
            return "pointing"
        if _thumb_up_others_curled(landmarks):
            return "thumbs_up"
        if _all_fingers_extended(landmarks):
            return "open_palm"
        if _all_fingers_curled(landmarks):
            return "fist"
    except (IndexError, TypeError, KeyError):
        pass
    return "unknown"
