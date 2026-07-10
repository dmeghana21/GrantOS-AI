import os
import faiss
import numpy as np
from typing import List, Dict


class FaissIndex:
    def __init__(self, base_path: str, embedding_dim: int = 384):
        self.base = os.path.abspath(base_path)
        os.makedirs(self.base, exist_ok=True)
        self.dim = embedding_dim

    def _index_path(self, organization_id: str):
        return os.path.join(self.base, f"faiss_{organization_id}.index")

    def index_exists(self, organization_id: str) -> bool:
        return os.path.exists(self._index_path(organization_id))

    def _load_or_create(self, organization_id: str):
        path = self._index_path(organization_id)
        if os.path.exists(path):
            return faiss.read_index(path)
        index = faiss.IndexFlatL2(self.dim)
        return index

    def add_vectors(self, organization_id: str, vectors: List[np.ndarray], chunks: List[Dict]):
        index = self._load_or_create(organization_id)
        arr = np.vstack(vectors).astype('float32')
        index.add(arr)
        faiss.write_index(index, self._index_path(organization_id))

        # store id mapping
        mapping_path = os.path.join(self.base, f"mapping_{organization_id}.json")
        import json
        existing = []
        if os.path.exists(mapping_path):
            with open(mapping_path, "r") as f:
                existing = json.load(f)
        # store chunk id in same order as vectors added
        for c in chunks:
            existing.append({"id": c.get("id")})
        with open(mapping_path, "w") as f:
            json.dump(existing, f, indent=2)

    def search(self, organization_id: str, query_vector: List[float], top_k: int = 5) -> List[Dict]:
        path = self._index_path(organization_id)
        if not os.path.exists(path):
            return []
        index = faiss.read_index(path)
        import numpy as np
        q = np.array([query_vector]).astype('float32')
        D, I = index.search(q, top_k)
        ids = I[0].tolist()

        mapping_path = os.path.join(self.base, f"mapping_{organization_id}.json")
        import json
        if not os.path.exists(mapping_path):
            return []
        with open(mapping_path, "r") as f:
            mapping = json.load(f)
        results = []
        for idx in ids:
            if idx is None or idx < 0 or idx >= len(mapping):
                continue
            results.append({"id": mapping[idx].get("id"), "score": float(D[0][ids.index(idx)])})
        return results

    def rebuild_index(self, organization_id: str, chunks: List[Dict]):
        """Rebuild FAISS index from scratch using provided chunks. Used when documents are deleted."""
        from .embeddings import EmbeddingService
        
        # Delete existing index and mapping
        index_path = self._index_path(organization_id)
        mapping_path = os.path.join(self.base, f"mapping_{organization_id}.json")
        if os.path.exists(index_path):
            os.remove(index_path)
        if os.path.exists(mapping_path):
            os.remove(mapping_path)
        
        if not chunks:
            return
        
        # Regenerate embeddings for all chunks
        embedder = EmbeddingService()
        texts = [c["text"] for c in chunks]
        vectors = embedder.embed_texts(texts)
        
        # Create new index with all vectors
        self.add_vectors(organization_id, vectors, chunks)
