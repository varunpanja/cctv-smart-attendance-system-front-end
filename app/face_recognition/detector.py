import cv2
import numpy as np
from ultralytics import YOLO
import os

class FaceDetector:
    def __init__(self):
        try:
            self.model = YOLO('yolov8n-face.pt')
        except:
            self.model = YOLO('yolov8n.pt')

        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

    def detect_faces(self, image):
        try:
            results = self.model(image, verbose=False)
            faces = []

            if len(results) > 0 and len(results[0].boxes) > 0:
                for box in results[0].boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = float(box.conf[0])

                    if conf > 0.5:
                        faces.append({
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'confidence': conf
                        })
            else:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                detected_faces = self.face_cascade.detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                )

                for (x, y, w, h) in detected_faces:
                    faces.append({
                        'bbox': [x, y, x + w, y + h],
                        'confidence': 0.9
                    })

            return faces
        except Exception as e:
            print(f"Face detection error: {str(e)}")
            return []

    def crop_face(self, image, bbox):
        x1, y1, x2, y2 = bbox

        padding = 20
        x1 = max(0, x1 - padding)
        y1 = max(0, y1 - padding)
        x2 = min(image.shape[1], x2 + padding)
        y2 = min(image.shape[0], y2 + padding)

        face_crop = image[y1:y2, x1:x2]

        if face_crop.size == 0:
            return None

        return face_crop
