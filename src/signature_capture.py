"""
Signature Capture - Record index fingertip path when user pinches (Use Case 2).
Stories: C3 (sign in the air), D4 (time-ordered 2D points).
"""

import cv2
import numpy as np


class SignatureCapture:
    """
    Records 2D points from the index fingertip while the user is pinching.
    Each continuous pinch is one stroke; releasing starts a new stroke on next pinch.
    """

    def __init__(self):
        self._strokes: list[list[tuple[float, float]]] = []
        self._current_stroke: list[tuple[float, float]] = []

    def add_point(self, x: float, y: float) -> None:
        """Add a point (normalized 0-1) to the current stroke."""
        self._current_stroke.append((float(x), float(y)))

    def end_stroke(self) -> None:
        """Finish the current stroke (e.g. user released pinch)."""
        if self._current_stroke:
            self._strokes.append(self._current_stroke)
            self._current_stroke = []

    def clear(self) -> None:
        """Clear all strokes."""
        self._strokes = []
        self._current_stroke = []

    def get_path(self) -> list[list[tuple[float, float]]]:
        """
        Return time-ordered signature path for storage/verification (D4).
        Each element is a stroke: list of (x, y) normalized points.
        """
        result = [list(s) for s in self._strokes]
        if self._current_stroke:
            result.append(list(self._current_stroke))
        return result

    def has_content(self) -> bool:
        """True if there is at least one stroke or any points in current stroke."""
        return bool(self._strokes) or bool(self._current_stroke)

    def draw(self, canvas_bgr: np.ndarray, color: tuple[int, int, int] = (0, 0, 0), thickness: int = 2) -> None:
        """Draw all strokes on the canvas (BGR image). Points are normalized 0-1."""
        h, w = canvas_bgr.shape[:2]
        for stroke in self.get_path():
            for i in range(len(stroke) - 1):
                x1, y1 = stroke[i]
                x2, y2 = stroke[i + 1]
                pt1 = (int(x1 * w), int(y1 * h))
                pt2 = (int(x2 * w), int(y2 * h))
                cv2.line(canvas_bgr, pt1, pt2, color, thickness)
