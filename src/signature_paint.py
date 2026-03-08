"""
Signature paint styles - different ways to render a path on canvas.
Decouples capture/processing from display: switch paint styles without changing capture.
"""

from abc import ABC, abstractmethod
import cv2
import numpy as np

# Path = list of strokes, each stroke = list of (x, y) normalized points
Path = list[list[tuple[float, float]]]


class PaintStyle(ABC):
    """Renders a path onto a BGR canvas. Points are normalized 0-1."""

    @abstractmethod
    def draw(
        self,
        canvas_bgr: np.ndarray,
        path: Path,
        color: tuple[int, int, int] = (0, 0, 0),
        thickness: int = 2,
        **kwargs,
    ) -> None:
        """Draw the path on the canvas."""
        pass


class LinePaint(PaintStyle):
    """Straight line segments between consecutive points. Simple, rigid."""

    def draw(
        self,
        canvas_bgr: np.ndarray,
        path: Path,
        color: tuple[int, int, int] = (0, 0, 0),
        thickness: int = 2,
        **kwargs,
    ) -> None:
        h, w = canvas_bgr.shape[:2]
        for stroke in path:
            for i in range(len(stroke) - 1):
                x1, y1 = stroke[i]
                x2, y2 = stroke[i + 1]
                pt1 = (int(x1 * w), int(y1 * h))
                pt2 = (int(x2 * w), int(y2 * h))
                cv2.line(canvas_bgr, pt1, pt2, color, thickness)


class SmoothPaint(PaintStyle):
    """
    Quadratic Bézier curves through points for smooth, fluid strokes.
    For each consecutive 3 points (p0, p1, p2), draws a curve from p0 to p2 with p1 as control.
    """

    def __init__(self, samples_per_segment: int = 12):
        self.samples_per_segment = max(2, samples_per_segment)

    def draw(
        self,
        canvas_bgr: np.ndarray,
        path: Path,
        color: tuple[int, int, int] = (0, 0, 0),
        thickness: int = 2,
        **kwargs,
    ) -> None:
        h, w = canvas_bgr.shape[:2]

        def to_px(x: float, y: float) -> tuple[int, int]:
            return (int(x * w), int(y * h))

        def bezier2(p0: tuple, p1: tuple, p2: tuple, t: float) -> tuple[float, float]:
            """Quadratic Bézier: B(t) = (1-t)²P0 + 2(1-t)tP1 + t²P2"""
            u = 1 - t
            x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
            y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
            return (x, y)

        for stroke in path:
            if len(stroke) < 2:
                continue
            if len(stroke) == 2:
                pt1 = to_px(stroke[0][0], stroke[0][1])
                pt2 = to_px(stroke[1][0], stroke[1][1])
                cv2.line(canvas_bgr, pt1, pt2, color, thickness)
                continue
            pts = []
            for i in range(len(stroke) - 2):
                p0, p1, p2 = stroke[i], stroke[i + 1], stroke[i + 2]
                for k in range(self.samples_per_segment):
                    t = k / self.samples_per_segment
                    b = bezier2(p0, p1, p2, t)
                    pts.append(to_px(b[0], b[1]))
            # Last segment: use last two points as line
            p0, p1 = stroke[-2], stroke[-1]
            for k in range(self.samples_per_segment):
                t = k / self.samples_per_segment
                x = p0[0] + t * (p1[0] - p0[0])
                y = p0[1] + t * (p1[1] - p0[1])
                pts.append(to_px(x, y))
            if len(pts) >= 2:
                pts = np.array(pts, dtype=np.int32)
                cv2.polylines(canvas_bgr, [pts], False, color, thickness)


class BrushPaint(PaintStyle):
    """
    Soft brush effect: variable thickness with slight taper, antialiased look.
    Uses multiple overlaid lines with decreasing thickness for a softer edge.
    """

    def __init__(self, base_thickness: int = 4, layers: int = 3):
        self.base_thickness = base_thickness
        self.layers = max(1, layers)

    def draw(
        self,
        canvas_bgr: np.ndarray,
        path: Path,
        color: tuple[int, int, int] = (0, 0, 0),
        thickness: int = 2,
        **kwargs,
    ) -> None:
        h, w = canvas_bgr.shape[:2]
        t = self.base_thickness if thickness <= 0 else thickness
        for stroke in path:
            for i in range(len(stroke) - 1):
                x1, y1 = stroke[i]
                x2, y2 = stroke[i + 1]
                pt1 = (int(x1 * w), int(y1 * h))
                pt2 = (int(x2 * w), int(y2 * h))
                for layer in range(self.layers):
                    tt = max(1, t - layer)
                    cv2.line(canvas_bgr, pt1, pt2, color, tt)
