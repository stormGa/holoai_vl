import logging
import sys

class TraceLogger:
    """
    统一日志包装器，强制实施 LogID 追踪。
    格式: [时间] [级别] [LogID] [组件] 消息
    """
    _configured = False

    @staticmethod
    def configure():
        if TraceLogger._configured:
            return
        
        handler = logging.StreamHandler(sys.stdout)
        # 自定义格式，因为我们会手动控制 LogID 的显示位置
        formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s', datefmt='%H:%M:%S')
        handler.setFormatter(formatter)
        
        root_logger = logging.getLogger()
        if not root_logger.handlers:
            root_logger.setLevel(logging.INFO)
            root_logger.addHandler(handler)
        
        TraceLogger._configured = True

    @staticmethod
    def get_logger(component_name: str, log_id: str = "SYSTEM"):
        """
        返回一个带有 LogID 上下文的日志适配器。
        """
        TraceLogger.configure()
        return LogAdapter(logging.getLogger(component_name), log_id, component_name)

class LogAdapter:
    def __init__(self, logger, log_id, component):
        self.logger = logger
        self.log_id = log_id
        self.component = component

    def info(self, msg, *args, **kwargs):
        self.logger.info(f"[{self.log_id}] [{self.component}] {msg}", *args, **kwargs)

    def warning(self, msg, *args, **kwargs):
        self.logger.warning(f"[{self.log_id}] [{self.component}] {msg}", *args, **kwargs)

    def error(self, msg, *args, **kwargs):
        self.logger.error(f"[{self.log_id}] [{self.component}] {msg}", *args, **kwargs)
