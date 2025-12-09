import cv2
import time
import threading
import queue
from core.types import FramePacket, DetectionResult
from guard_layer.motion_detector import MotionGuard
from detective_layer.identity_manager import IdentityManager
from detective_layer.vlm_client import VLMClient
from detective_layer.prompt_factory import PromptFactory
from memory_layer.event_logger import EventLogger

class Orchestrator:
    """
    Core: Manages the 4-Layer pipeline.
    """
    def __init__(self):
        # Queues
        self.analysis_queue = queue.Queue(maxsize=5) # Drop if too full
        self.running = True

        # Layers
        self.guard = MotionGuard()
        self.identity_mgr = IdentityManager()
        self.vlm = VLMClient()
        self.memory = EventLogger()

    def producer_loop(self):
        """
        Layer 1 Loop: Reads Camera -> Guard -> Queue
        """
        cap = cv2.VideoCapture(0)
        print("[Core] Camera started.")
        
        while self.running:
            ret, frame = cap.read()
            if not ret:
                break

            # 1. Guard Check
            motion_score = self.guard.process(frame)
            if self.guard.should_trigger(motion_score):
                now = time.time()
                print(f"[Guard] Triggered! Motion Score: {motion_score:.2f}")
                
                # Create Packet
                packet = FramePacket(
                    timestamp=now,
                    frame=frame.copy(), # Important to copy!
                    trigger_source="MOTION",
                    motion_score=motion_score
                )

                # Push to Queue (Non-blocking)
                try:
                    self.analysis_queue.put_nowait(packet)
                except queue.Full:
                    print("[Core] Queue full! Dropping frame.")

            # Display
            cv2.imshow('Guardian View', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.running = False
                break
        
        cap.release()
        cv2.destroyAllWindows()

    def consumer_loop(self):
        """
        Layer 2 Loop: Queue -> Detective -> Memory
        """
        print("[Core] Detective thread waiting...")
        while self.running:
            try:
                # Wait for work
                packet = self.analysis_queue.get(timeout=1.0)
            except queue.Empty:
                continue

            # 2. Detective Work
            print(f"[Detective] Analyzing frame from {packet.timestamp:.2f}...")
            
            # A. Identify
            identities = self.identity_mgr.identify(packet.frame)
            
            # B. Generate Prompt
            prompt = PromptFactory.create_prompt(identities)
            
            # C. VLM Analysis
            description = self.vlm.analyze(packet.frame, prompt)
            
            # 3. Create Result
            result = DetectionResult(
                timestamp=packet.timestamp,
                identities=identities,
                context_description=description
            )

            # 4. Memory Log
            self.memory.log_event(result)
            
            self.analysis_queue.task_done()

    def start(self):
        # Start Threads
        consumer = threading.Thread(target=self.consumer_loop, daemon=True)
        consumer.start()

        # Run Producer in Main Thread
        self.producer_loop() 
