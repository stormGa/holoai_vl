import time
import random
from core.logging.trace_logger import TraceLogger

class VLMAdapter:
    """
    基础设施层：视觉理解 (Vision)。
    模拟调用大模型 API。
    """
    def __init__(self):
        self.logger = TraceLogger.get_logger("VLMAdapter")

    def analyze(self, frame, prompt: str, log_id: str) -> str:
        logger = TraceLogger.get_logger("VLMAdapter", log_id)
        
        logger.info(f"正在发送图片至 VLM，提示词注入: '{prompt[:30]}...'")
        
        # 模拟网络延迟
        time.sleep(1.0) 
        
        # 模拟返回
        if "Wang" in prompt:
            result = "王总正站在窗边看文件。"
        elif "User" in prompt:
            result = "用户正在喝水。"
        else:
            options = [
                "一个人正在敲代码。",
                "有人走过了门口。",
                "房间是空的，只有桌子。"
            ]
            result = random.choice(options)
            
        logger.info(f"VLM 返回结果: {result}")
        return result
