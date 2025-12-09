import time
import threading
import queue
import uuid
import cv2

from core.types import FramePacket, DetectionResult
from core.logging.trace_logger import TraceLogger
from infrastructure.guard.motion_detector import MotionDetector
from infrastructure.recognition.identity_manager import IdentityManager
from infrastructure.vision.vlm_adapter import VLMAdapter
from infrastructure.storage.event_store import EventStore

class VideoAnalysisService:
    """
    服务层：视频分析服务。
    职责：
    1. 管理生命周期 (开始/停止)。
    2. 接收运动信号，生成 LogID。
    3. 编排 Identity -> Vision -> Storage 的调用链。
    """
    def __init__(self):
        self.logger = TraceLogger.get_logger("VideoService")
        self.queue = queue.Queue(maxsize=5)
        self.running = False
        
        # 初始化基础设施
        self.guard = MotionDetector()
        self.identity = IdentityManager()
        self.vision = VLMAdapter()
        self.store = EventStore()

        self.worker_thread = threading.Thread(target=self._analysis_loop, daemon=True)

    def start(self):
        self.running = True
        self.worker_thread.start()
        self.logger.info("服务已启动，后台分析线程就绪。")
        self._capture_loop()

    def _capture_loop(self):
        """
        生产者循环：读取摄像头 -> 守卫过滤
        """
        cap = cv2.VideoCapture(0)
        self.logger.info("摄像头已打开，开始监控...")

        while self.running:
            ret, frame = cap.read()
            if not ret:
                break
            
            # --- 守卫层检查 (无 LogID) ---
            score = self.guard.process(frame)
            if self.guard.should_trigger(score):
                # !!! 关键点：在此处生成本次事件的 LogID !!!
                trace_id = uuid.uuid4().hex[:8]
                now = time.time()
                
                # 获取特定上下文的 logger
                req_logger = TraceLogger.get_logger("VideoService", trace_id)
                req_logger.info(f"检测到运动 (Score: {score:.1f})，生成任务 ID: {trace_id}")

                packet = FramePacket(
                    trace_id=trace_id,
                    timestamp=now,
                    frame=frame.copy(),
                    trigger_source="MOTION",
                    motion_score=score
                )

                try:
                    self.queue.put_nowait(packet)
                    req_logger.info("已推入分析队列。")
                except queue.Full:
                    req_logger.warning("队列已满，丢弃本次请求。")

            # 显示 (可选)
            cv2.imshow('Service View', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.running = False
                break
        
        cap.release()
        cv2.destroyAllWindows()

    def _analysis_loop(self):
        """
        消费者循环：分析处理
        """
        while self.running:
            try:
                packet = self.queue.get(timeout=1.0)
            except queue.Empty:
                continue
            
            # 从 packet 中恢复 LogID
            log_id = packet.trace_id
            
            # --- 调用链编排 ---
            # 1. 识人
            identities = self.identity.identify(packet.frame, log_id)
            
            # 2. 构建提示词 (简单工厂逻辑内联)
            names_str = ", ".join(identities) if identities else "画面中的人"
            prompt = f"识别系统检测到了: [{names_str}]。请完成两件事：1. 判断当前场景是在哪里（办公室、家里、户外等）？ 2. 描述{names_str}具体在做什么。"
            
            # 3. 视觉理解
            desc = self.vision.analyze(packet.frame, prompt, log_id)
            
            # 4. 存储
            result = DetectionResult(
                trace_id=log_id,
                timestamp=packet.timestamp,
                identities=identities,
                context_description=desc
            )
            self.store.save_event(result, log_id)
            
            self.queue.task_done()
