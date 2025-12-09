from services.video_analysis_service import VideoAnalysisService
from core.logging.trace_logger import TraceLogger
import time
import os
import cv2

def create_dummy_images():
    """
    为了测试方便，如果 known_faces 为空，创建一个假的已知人物（用一张纯色图假装，虽然无法识别出人脸，但能保证目录存在）。
    注意：face_recognition 需要真实人脸才能编码。
    这里仅确保目录存在。用户需要手动放照片才能测试“认识的人”。
    """
    if not os.path.exists("known_faces"):
        os.makedirs("known_faces")
        print("[Test] 创建 known_faces 目录。请放入带人脸的图片（如 boss.jpg）以测试熟人识别。")
    
    if not os.path.exists("unknown_faces"):
        os.makedirs("unknown_faces")

def run_integration_test():
    """
    集成测试：调用本地摄像头，运行视频分析服务。
    """
    # 1. 准备环境
    create_dummy_images()
    
    # 2. 配置日志
    TraceLogger.configure()
    logger = TraceLogger.get_logger("TestRunner")
    
    logger.info("=== 开始集成测试 ===")
    logger.info("测试目标：")
    logger.info("1. 调用 Windows 本地摄像头")
    logger.info("2. 分析人物 (如果不认识 -> 存入 unknown_faces)")
    logger.info("3. 判断场景 (通过 VLM 提示词)")
    
    # 3. 启动服务
    service = VideoAnalysisService()
    service.start()
    
    # 4. 运行循环 (模拟主程序保持运行)
    try:
        while service.running:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("测试结束，停止服务...")
        service.running = False

if __name__ == "__main__":
    run_integration_test()
