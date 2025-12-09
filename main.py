from services.video_analysis_service import VideoAnalysisService
from core.logging.trace_logger import TraceLogger

if __name__ == "__main__":
    # 配置根日志
    TraceLogger.configure()
    logger = TraceLogger.get_logger("Main")
    
    logger.info("=== 全感知识别系统 (Service-Oriented) 启动 ===")
    
    app = VideoAnalysisService()
    try:
        app.start()
    except KeyboardInterrupt:
        logger.info("系统正在停止...")
