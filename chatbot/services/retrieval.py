
from chatbot.services.embeddings import EmbeddingService
from chatbot.services.vector_store import VectorStore
from documents.models import Documentschunk
from django.conf import settings
import os


class RetrievalService:

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()

        self.index_path = os.path.join(
            settings.BASE_DIR,
            "faiss_index.index"
        )

        self.vector_store.load_index(self.index_path)

    def generate_query_embedding(self, query):
        return self.embedding_service.generate_embedding(query)

    def search_similar_chunks(self, query_embedding, top_k=5):
        scores, ids = self.vector_store.search(
            query_embedding,
            top_k
        )

        return scores[0], ids[0]

    def retrieve_chunks(self, chunk_ids, document_id=None):

        valid_ids = [
            int(chunk_id)
            for chunk_id in chunk_ids
            if chunk_id != -1
        ]

        queryset = Documentschunk.objects.filter(
            id__in=valid_ids
        )

        if document_id is not None:
            queryset = queryset.filter(
                document_id=document_id
            )

        chunk_map = {
            chunk.id: chunk
            for chunk in queryset.select_related("document")
        }

        return [
            chunk_map[chunk_id]
            for chunk_id in valid_ids
            if chunk_id in chunk_map
        ]

    def retrieve(self, query, top_k=5, document_id=None):

        query_embedding = self.generate_query_embedding(query)

        total_vectors = self.vector_store.index.ntotal

        if total_vectors == 0:
            return {
                "query": query,
                "chunks": [],
                "scores": []
            }

        # If a document is selected, search the complete index.
        # Otherwise, retrieve only the globally top-ranked chunks.
        if document_id is not None:
            search_k = total_vectors
        else:
            search_k = min(top_k, total_vectors)

        scores, ids = self.search_similar_chunks(
            query_embedding,
            top_k=search_k
        )

        valid_pairs = [
            (int(chunk_id), float(score))
            for chunk_id, score in zip(ids, scores)
            if chunk_id != -1
        ]

        chunk_ids = [chunk_id for chunk_id, score in valid_pairs]

        chunks = self.retrieve_chunks(
            chunk_ids,
            document_id=document_id
        )

        chunk_map = {
            chunk.id: chunk
            for chunk in chunks
        }

        retrieved_chunks = []
        retrieved_scores = []

        for chunk_id, score in valid_pairs:

            chunk = chunk_map.get(chunk_id)

            if chunk is not None:
                retrieved_chunks.append(chunk)
                retrieved_scores.append(score)

            if len(retrieved_chunks) == top_k:
                break

        return {
            "query": query,
            "chunks": retrieved_chunks,
            "scores": retrieved_scores
        }
