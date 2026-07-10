from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List


class EmbeddingService:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        # dimension inferred from model
        self.dim = self.model.get_sentence_embedding_dimension()

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        # returns list of float vectors
        vecs = self.model.encode(texts, convert_to_numpy=True)
        return [v.astype('float32') for v in vecs]

    def embed_text(self, text: str) -> List[float]:
        v = self.model.encode([text], convert_to_numpy=True)[0]
        return v.astype('float32')
