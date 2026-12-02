
import json
import os

from django.conf import settings

from documents.models import Documentschunk
from chatbot.services.embeddings import EmbeddingService
from chatbot.services.vector_store import VectorStore


class IndexingService:

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()

        self.index_path = os.path.join(
            settings.BASE_DIR,
            "faiss_index.index"
        )

        self.metadata_path = os.path.join(
            settings.BASE_DIR,
            "vector_store_metadata.json"
        )

        # Load existing FAISS index
        self.vector_store.load_index(self.index_path)

        # Load existing metadata
        if os.path.exists(self.metadata_path):
            with open(self.metadata_path, "r") as file:
                self.metadata = json.load(file)
        else:
            self.metadata = {}

    def get_document_chunks(self, document):
        return Documentschunk.objects.filter(
            document=document
        ).order_by("id")

    def extract_chunk_data(self, chunks):
        texts = [chunk.text for chunk in chunks]
        ids = [chunk.id for chunk in chunks]

        return texts, ids

    def generate_chunk_embeddings(self, texts):
        return self.embedding_service.generate_embeddings(texts)

    def store_embeddings(self, embeddings, ids):
        self.vector_store.add_embeddings(embeddings, ids)

    def save_vector_index(self):
        self.vector_store.save_index(self.index_path)

    def save_metadata(self):
        with open(self.metadata_path, "w") as file:
            json.dump(self.metadata, file, indent=4)

    def index_document(self, document):

        document_id = str(document.id)

        try:
            # 1. Fetch chunks
            chunks = list(self.get_document_chunks(document))

            if not chunks:
                document.indexing_status = "failed"
                document.save(update_fields=["indexing_status"])
                return 0

            # 2. Extract text and IDs
            texts, ids = self.extract_chunk_data(chunks)

            # 3. Generate embeddings BEFORE removing old vectors
            embeddings = self.generate_chunk_embeddings(texts)

            # 4. Remove previous document vectors
            old_ids = self.metadata.get(document_id, [])

            if old_ids:
                self.vector_store.remove_embeddings(old_ids)

            # 5. Store new embeddings
            self.store_embeddings(embeddings, ids)

            # 6. Update metadata
            self.metadata[document_id] = ids

            # 7. Persist index and metadata
            self.save_vector_index()
            self.save_metadata()

            # 8. Update status
            document.indexing_status = "completed"
            document.save(update_fields=["indexing_status"])

            return len(ids)

        except Exception:
            document.indexing_status = "failed"
            document.save(update_fields=["indexing_status"])
            raise
