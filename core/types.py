from dataclasses import dataclass, field
import typing
import numpy as np

@dataclass
class FramePacket:
    """
    包含 Trace ID 的标准帧数据包，用于全链路追踪。
    """
    trace_id: str  # 本次处理流程的唯一 LogID
    timestamp: float
    frame: np.ndarray
    trigger_source: str
    motion_score: float = 0.0

@dataclass
class DetectionResult:
    """
    包含 Trace ID 的检测结果。
    """
    trace_id: str
    timestamp: float
    identities: typing.List[str] = field(default_factory=list)
    context_description: str = ""
    original_frame_path: str = ""
