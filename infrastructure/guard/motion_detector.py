import cv2
import numpy as np
import time
from core.logging.trace_logger import TraceLogger

class MotionDetector:
    """
    基础设施层：运动检测器 (Guard)。
    职责：计算画面变化率。
    """
    def __init__(self, threshold=5.0, min_interval=1.0):
        self.prev_gray = None
        self.threshold = threshold
        self.min_interval = min_interval
        self.last_trigger_time = 0
        # 默认 logger，用于初始化等不带 log_id 的日志
        self.logger = TraceLogger.get_logger("MotionDetector")

    def process(self, frame) -> float:
        """
        计算运动得分。此步骤通常极其频繁，不建议打印 Info 日志，除非调试。
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        motion_score = 0.0

        if self.prev_gray is not None:
            frame_delta = cv2.absdiff(self.prev_gray, gray)
            thresh = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
            motion_score = np.sum(thresh) / 10000.0

        self.prev_gray = gray
        return motion_score

    def should_trigger(self, motion_score: float) -> bool:
        now = time.time()
        if motion_score > self.threshold and (now - self.last_trigger_time > self.min_interval):
            self.last_trigger_time = now
            return True
        return False
