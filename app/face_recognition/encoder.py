import torch
import numpy as np
from facenet_pytorch import InceptionResnetV1, MTCNN
from PIL import Image
import cv2

class FaceEncoder:
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

        self.mtcnn = MTCNN(
            image_size=160,
            margin=0,
            device=self.device,
            post_process=True
        )

        self.model = InceptionResnetV1(pretrained='vggface2').eval().to(self.device)

    def encode_face(self, face_image):
        try:
            if isinstance(face_image, np.ndarray):
                face_image = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
                face_image = Image.fromarray(face_image)

            face_tensor = self.mtcnn(face_image)

            if face_tensor is None:
                return None

            face_tensor = face_tensor.unsqueeze(0).to(self.device)

            with torch.no_grad():
                embedding = self.model(face_tensor)

            embedding_np = embedding.cpu().numpy().flatten()

            return embedding_np.tolist()

        except Exception as e:
            print(f"Face encoding error: {str(e)}")
            return None

    def encode_face_from_base64(self, base64_string):
        try:
            import base64

            img_data = base64.b64decode(base64_string.split(',')[1] if ',' in base64_string else base64_string)
            nparr = np.frombuffer(img_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            return self.encode_face(image)
        except Exception as e:
            print(f"Base64 encoding error: {str(e)}")
            return None
