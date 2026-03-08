"""
Signature path processors - transform raw capture data before storage or display.
Decouples capture from paint: processors can smooth, resample, or filter the path.
"""

from abc import ABC, abstractmethod

# Path = list of strokes, each stroke = list of (x, y) normalized points
Path = list[list[tuple[float, float]]]


class PathProcessor(ABC):
    """Transforms a raw path into a processed path. Implementations can smooth, resample, etc."""

    @abstractmethod
    def process(self, path: Path) -> Path:
        """Return a transformed path. Input and output are list of strokes."""
        pass


class IdentityProcessor(PathProcessor):
    """No transformation - returns path as-is."""

    def process(self, path: Path) -> Path:
        return [list(stroke) for stroke in path]


class SmoothProcessor(PathProcessor):
    """
    Smooth the path using a moving average to reduce jitter and rigidity.
    Produces fewer, smoother points - not 1:1 with captured points.
    """

    def __init__(self, window_size: int = 5):
        self.window_size = max(1, window_size)

    def process(self, path: Path) -> Path:
        result = []
        for stroke in path:
            if len(stroke) < 2:
                result.append(list(stroke))
                continue
            smoothed = self._smooth_stroke(stroke)
            result.append(smoothed)
        return result

    def _smooth_stroke(self, stroke: list[tuple[float, float]]) -> list[tuple[float, float]]:
        n = len(stroke)
        w = min(self.window_size, n)
        half = w // 2
        out = []
        for i in range(n):
            start = max(0, i - half)
            end = min(n, i + half + 1)
            window = stroke[start:end]
            mx = sum(p[0] for p in window) / len(window)
            my = sum(p[1] for p in window) / len(window)
            out.append((mx, my))
        return out


class ResampleProcessor(PathProcessor):
    """
    Resample each stroke to a fixed number of points for consistent density.
    Uses linear interpolation along the stroke length.
    """

    def __init__(self, points_per_stroke: int = 50):
        self.points_per_stroke = max(2, points_per_stroke)

    def process(self, path: Path) -> Path:
        result = []
        for stroke in path:
            if len(stroke) < 2:
                result.append(list(stroke))
                continue
            resampled = self._resample_stroke(stroke)
            result.append(resampled)
        return result

    def _resample_stroke(self, stroke: list[tuple[float, float]]) -> list[tuple[float, float]]:
        n = len(stroke)
        # Cumulative arc length
        lengths = [0.0]
        for i in range(1, n):
            dx = stroke[i][0] - stroke[i - 1][0]
            dy = stroke[i][1] - stroke[i - 1][1]
            lengths.append(lengths[-1] + (dx * dx + dy * dy) ** 0.5)
        total = lengths[-1]
        if total <= 0:
            return list(stroke)
        out = []
        for k in range(self.points_per_stroke):
            t = k / (self.points_per_stroke - 1) if self.points_per_stroke > 1 else 0
            target = t * total
            # Find segment
            for i in range(n - 1):
                if lengths[i] <= target <= lengths[i + 1]:
                    seg_len = lengths[i + 1] - lengths[i]
                    if seg_len <= 0:
                        out.append(stroke[i])
                    else:
                        u = (target - lengths[i]) / seg_len
                        x = stroke[i][0] + u * (stroke[i + 1][0] - stroke[i][0])
                        y = stroke[i][1] + u * (stroke[i + 1][1] - stroke[i][1])
                        out.append((x, y))
                    break
            else:
                out.append(stroke[-1])
        return out
