from sentence_transformers import SentenceTransformer

class EmbeddingService:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def get_embedding(self, text: str):
        # Turns text into 384 numbers
        embedding = self.model.encode(text)
        return embedding.tolist()