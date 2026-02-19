import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import json

class FaceMatcher:
    def __init__(self, threshold=0.6):
        self.threshold = threshold

    def compare_embeddings(self, embedding1, embedding2):
        if isinstance(embedding1, str):
            embedding1 = json.loads(embedding1)
        if isinstance(embedding2, str):
            embedding2 = json.loads(embedding2)

        emb1 = np.array(embedding1).reshape(1, -1)
        emb2 = np.array(embedding2).reshape(1, -1)

        similarity = cosine_similarity(emb1, emb2)[0][0]

        return float(similarity)

    def find_best_match(self, query_embedding, stored_embeddings):
        best_match = None
        best_score = -1

        for stored_emb in stored_embeddings:
            score = self.compare_embeddings(query_embedding, stored_emb['embedding_vector'])

            if score > best_score:
                best_score = score
                best_match = stored_emb

        if best_score >= self.threshold:
            return best_match, best_score

        return None, best_score

    def match_face(self, query_embedding, stored_embeddings):
        match, confidence = self.find_best_match(query_embedding, stored_embeddings)

        if match:
            return {
                'matched': True,
                'student_id': match['student_id'],
                'confidence': confidence
            }

        return {
            'matched': False,
            'confidence': confidence
        }
