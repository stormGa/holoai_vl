import cv2
import numpy as np
import time

class MotionGuard:
    """
    Layer 1: The Guard.
    Responsible for filtering out static frames using optical flow or frame differencing.
    """
    def __init__(self, threshold=5.0, min_interval=1.0):
        self.prev_gray = None
        self.threshold = threshold
        self.min_interval = min_interval
        self.last_trigger_time = 0

    def process(self, frame) -> float:
        """
        Returns a motion score. Higher means more movement.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        motion_score = 0.0

        if self.prev_gray is not None:
            # simple absdiff
            frame_delta = cv2.absdiff(self.prev_gray, gray)
            thresh = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
            motion_score = np.sum(thresh) / 10000.0 # Normalize a bit

        self.prev_gray = gray
        return motion_score

    def should_trigger(self, motion_score: float) -> bool:
        """
        Decides if this frame is worth sending to L2.
        Includes a debouncer (min_interval).
        """
        now = time.time()
        if motion_score > self.threshold and (now - self.last_trigger_time > self.min_interval):
            self.last_trigger_time = now
            return True
        return False
