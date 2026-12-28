from pathlib import Path

from .embedder import TextEmbedder
from .vector_store import load_vector_store


class PolicyRetriever:

    def __init__(
        self,
        vector_store_dir: Path,
        model_name: str,
        top_k: int = 5
    ):

        self.top_k = top_k

        self.index, self.chunks = load_vector_store(
            vector_store_dir
        )

        self.embedder = TextEmbedder(
            model_name=model_name
        )

    def search(self, query: str, top_k=None):

        if not query or not query.strip():
            raise ValueError(
                "Search query cannot be empty."
            )

        k = min(
            top_k or self.top_k,
            len(self.chunks)
        )

        query_embedding = self.embedder.encode_query(
            query
        )

        scores, indices = self.index.search(
            query_embedding,
            k
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):

            if idx < 0:
                continue

            chunk = self.chunks[int(idx)]

            results.append({
                "score": float(score),
                "chunk_id": chunk["chunk_id"],
                "document_id": chunk["document_id"],
                "document_name": chunk["document_name"],
                "category": chunk["category"],
                "section": chunk["section"],
                "content_types": chunk["content_types"],
                "text": chunk["text"]
            })

        return results