import numpy as np
from sentence_transformers import SentenceTransformer


class TextEmbedder:

    def __init__(
        self,
        model_name: str,
        batch_size: int = 32
    ):

        self.model_name = model_name
        self.batch_size = batch_size

        self.model = SentenceTransformer(model_name)

    def encode_documents(self, texts):

        embeddings = self.model.encode(
            texts,
            batch_size=self.batch_size,
            show_progress_bar=True,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return np.asarray(
            embeddings,
            dtype=np.float32
        )

    def encode_query(self, query: str):

        embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return np.asarray(
            embedding,
            dtype=np.float32
        )