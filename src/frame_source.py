"""
Frame Source - Camera capture and preprocessing.
Design: docs/use-case-01-design.md § 3.1
"""

import cv2


class FrameSource:
    """Acquires frames from the camera and prepares them for hand detection."""

    def __init__(self, device_index: int = 0, width: int = 640, height: int = 480):
        self._cap = cv2.VideoCapture(device_index)
        if not self._cap.isOpened():
            raise RuntimeError(f"Cannot open camera (device {device_index}). Check permissions and connection.")
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self._mirror = True

    def read(self) -> tuple[bool, object]:
        """
        Read one frame from the camera.
        Returns: (success, frame) - frame is RGB numpy array if success, else None.
        """
        ret, frame = self._cap.read()
        if not ret or frame is None:
            return False, None
        if self._mirror:
            frame = cv2.flip(frame, 1)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return True, frame_rgb

    def read_bgr(self) -> tuple[bool, object]:
        """Read one frame in BGR (for OpenCV display). Returns (success, frame)."""
        ret, frame = self._cap.read()
        if not ret or frame is None:
            return False, None
        if self._mirror:
            frame = cv2.flip(frame, 1)
        return True, frame

    def release(self) -> None:
        self._cap.release()
