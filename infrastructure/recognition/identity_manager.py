try:
    import face_recognition
    FACE_REC_AVAILABLE = True
except ImportError as e:
    FACE_REC_AVAILABLE = False
    print(f"[IdentityManager] Warning: face_recognition/dlib dependency missing or broken ({e}). Running in MOCK mode.")

import os
import cv2
import numpy as np
import time
from core.logging.trace_logger import TraceLogger

class IdentityManager:
    """
    基础设施层：身份识别 (Recognition)。
    """
    def __init__(self, known_faces_dir="known_faces"):
        self.known_faces_dir = known_faces_dir
        self.known_face_encodings = []
        self.known_face_names = []
        self.logger = TraceLogger.get_logger("IdentityManager")
        
        if FACE_REC_AVAILABLE:
            self.load_known_faces()
        else:
            self.logger.warning("人脸识别模块无法加载 (DLL Error)。系统将以[旁路模式]运行，仅检测人脸位置(OpenCV)或跳过识别。")

    def load_known_faces(self):
        if not FACE_REC_AVAILABLE: return

        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir, exist_ok=True)
            self.logger.warning(f"名录目录 {self.known_faces_dir} 不存在，已创建名为 known_faces 的空目录。")
            return

        self.logger.info(f"正在扫描目录: {self.known_faces_dir} ...")
        count = 0
        for filename in os.listdir(self.known_faces_dir):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                filepath = os.path.join(self.known_faces_dir, filename)
                try:
                    image = face_recognition.load_image_file(filepath)
                    encodings = face_recognition.face_encodings(image)
                    if len(encodings) > 0:
                        self.known_face_encodings.append(encodings[0])
                        name = os.path.splitext(filename)[0]
                        self.known_face_names.append(name)
                        count += 1
                except Exception as e:
                    self.logger.error(f"加载图片 {filename} 失败: {e}")
        self.logger.info(f"加载完成，共载入 {count} 个已知身份。")

    def identify(self, frame, log_id: str) -> list:
        """
        执行人脸识别。
        :param log_id: 本次请求的追踪 ID
        """
        logger = TraceLogger.get_logger("IdentityManager", log_id)
        
        # --- 旁路模式 (Mock Mode) ---
        if not FACE_REC_AVAILABLE:
            # 简单的 OpenCV 人脸检测后备方案 (haar cascade)
            # 或者直接返回空，为了演示流程，这里我们模拟一个结果
            logger.warning("正在使用 Mock 模式 (未检测到真实人脸库)。")
            return ["模拟用户"]

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame)
        
        if not face_locations:
            logger.info("未检测到人脸。")
            return []

        logger.info(f"检测到 {len(face_locations)} 张人脸，正在比对身份...")
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        found_names = []
        for i, face_encoding in enumerate(face_encodings):
            name = "Unknown"
            if self.known_face_encodings:
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding, tolerance=0.5)
                face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]
            
            # --- 新增功能：如果不认识，保存下来以便建立图库 ---
            if name == "Unknown":
                top, right, bottom, left = face_locations[i]
                # 裁剪人脸
                face_image = rgb_frame[top:bottom, left:right]
                # 保存
                timestamp = int(time.time() * 1000)
                unknown_filename = f"unknown_{timestamp}_{i}.jpg"
                save_path = os.path.join("unknown_faces", unknown_filename)
                
                # 转换回 BGR 保存
                try:
                    cv2.imwrite(save_path, cv2.cvtColor(face_image, cv2.COLOR_RGB2BGR))
                    logger.info(f"发现陌生人，已保存头像至: {save_path} (请重命名该文件以录入图库)")
                except Exception as e:
                    logger.error(f"保存陌生人头像失败: {e}")
                name = f"陌生人(ID:{timestamp})"

            found_names.append(name)
        
        logger.info(f"识别结果: {found_names}")
        return found_names
