import time
import random

class VLMClient:
    """
    Layer 2: Detective Component (Visual Understanding).
    Mock implementation of a Vision-Language Model client (e.g., MiniCPM, GPT-4o).
    """
    def __init__(self, model_name="minicpm-v-2.6"):
        self.model_name = model_name

    def analyze(self, frame, prompt: str) -> str:
        """
        Simulates sending the frame + prompt to a local/cloud VLM.
        Returns a text description.
        """
        # Simulate inference latency (e.g., 2 seconds)
        time.sleep(1.0) 
        
        # Mock responses based on prompt injection
        if "Wang" in prompt:
            return "Boss Wang is standing near the window holding a document."
        elif "User" in prompt:
            return "User is drinking water."
        else:
            options = [
                "A person is typing on a laptop.",
                "Someone is walking through the doorway.",
                "The room is empty, just a table visible."
            ]
            return random.choice(options)
