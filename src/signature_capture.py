"""
Signature Capture - Record index fingertip path when user pinches (Use Case 2).
Stories: C3 (sign in the air), D4 (time-ordered 2D points).
Raw points only; use signature_processors and signature_paint for transformation and display.
"""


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
