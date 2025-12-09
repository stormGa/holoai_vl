import json
import os
import time
from dataclasses import asdict
from core.types import DetectionResult

class EventLogger:
    """
    Layer 3: Memory Component.
    Writes structured events to disk.
    """
    def __init__(self, log_file="events.json"):
        self.log_file = log_file
        # Initialize file if empty
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w") as f:
                json.dump([], f)

    def log_event(self, result: DetectionResult):
        if not result:
            return

        entry = asdict(result)
        # Convert timestamp to readable string
        entry["time_str"] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(result.timestamp))
        
        print(f"[Memory] Logging event: {entry['time_str']} | Who: {entry['identities']} | Doing: {entry['context_description']}")

        # Read, Append, Write (Inefficient but simple for demo)
        data = []
        try:
            with open(self.log_file, "r") as f:
                data = json.load(f)
        except:
            pass
        
        data.append(entry)
        
        with open(self.log_file, "w") as f:
            json.dump(data, f, indent=2)
