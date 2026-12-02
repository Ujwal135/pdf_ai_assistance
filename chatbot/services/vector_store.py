
import faiss
import numpy as np
import os


class VectorStore:

    def __init__(self, dimension=384):
        self.dimension = dimension

        self.index = faiss.IndexIDMap(
            faiss.IndexFlatIP(dimension)
        )

    def add_embeddings(self, embeddings, ids):

        vectors = np.asarray(
            embeddings, dtype=np.float32
        )

        ids = np.asarray(
            ids, dtype=np.int64
        )

        if vectors.ndim != 2 or vectors.shape[1] != self.dimension:
            raise ValueError("Invalid embedding dimensions")

        if len(vectors) != len(ids):
            raise ValueError("Vectors and IDs mismatch")

        faiss.normalize_L2(vectors)

        self.index.add_with_ids(vectors, ids)

    def search(self, query_embedding, top_k=5):

        query_vector = np.asarray(
            [query_embedding], dtype=np.float32
        )

        faiss.normalize_L2(query_vector)

        scores, ids = self.index.search(
            query_vector, top_k
        )

        return scores, ids

    def save_index(self, path):

        faiss.write_index(self.index, path)

    def load_index(self, path):

        if os.path.exists(path):
            self.index = faiss.read_index(path)

        return self.index
    
    def remove_embeddings(self, ids):
        if not ids:
            return

        ids = np.asarray(ids, dtype=np.int64)

        self.index.remove_ids(ids)
