import json
import os
import time
from dataclasses import asdict
from core.types import DetectionResult
from core.logging.trace_logger import TraceLogger

class EventStore:
    """
    基础设施层：持久化存储 (Storage)。
    """
    def __init__(self, log_file="events.json"):
        self.log_file = log_file
        self.logger = TraceLogger.get_logger("EventStore")
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", encoding='utf-8') as f:
                json.dump([], f)

    def save_event(self, result: DetectionResult, log_id: str):
        logger = TraceLogger.get_logger("EventStore", log_id)
        
        entry = asdict(result)
        entry["time_str"] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(result.timestamp))
        
        logger.info(f"正在写入事件到 {self.log_file} ...")

        # 简单的读写操作
        data = []
        try:
            with open(self.log_file, "r", encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            logger.warning(f"读取旧日志失败: {e}，将创建新列表。")
        
        data.append(entry)
        
        with open(self.log_file, "w", encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        logger.info("事件保存成功。")
