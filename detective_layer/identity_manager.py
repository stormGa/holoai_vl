import face_recognition
import os
import cv2
import numpy as np

class IdentityManager:
    """
    Layer 2: Detective Component (Identity).
    Responsible for recognizing WHO is in the frame.
    """
    def __init__(self, known_faces_dir="known_faces"):
        self.known_faces_dir = known_faces_dir
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_known_faces()

    def load_known_faces(self):
        if not os.path.exists(self.known_faces_dir):
            # Create if not exists, but usually expected to be populated by user
            os.makedirs(self.known_faces_dir, exist_ok=True)
            return

        print(f"[IdentityManager] Scanning {self.known_faces_dir}...")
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
                        print(f"  > Loaded: {name}")
                except Exception as e:
                    print(f"  > Error {filename}: {e}")

    def identify(self, frame) -> list:
        """
        Returns list of names found in frame. e.g. ["Boss_Wang"]
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        found_names = []
        for face_encoding in face_encodings:
            name = "Unknown"
            if self.known_face_encodings:
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding, tolerance=0.5)
                face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]
            found_names.append(name)
        
        return found_names
