from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

class EmbeddingService:
    def __init__(self):
        self.model = SentenceTransformer(
            'all-MiniLM-L6-v2'
        )
        
    def generate_embedding(self,text):
        embedding = self.model.encode(text)
        return embedding
    
        
    def generate_embeddings(self,texts):
        embeddings = self.model.encode(texts)
        return embeddings
    