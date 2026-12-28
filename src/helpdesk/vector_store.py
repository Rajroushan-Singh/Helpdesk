import json
from pathlib import Path

import faiss
import numpy as np


def build_faiss_index(embeddings: np.ndarray):

    if embeddings.ndim != 2 or len(embeddings) == 0:
        raise ValueError(
            "Embeddings must be a non-empty 2D array."
        )

    dimension = embeddings.shape[1]

    # Inner product on normalized vectors = cosine similarity.
    index = faiss.IndexFlatIP(dimension)

    index.add(
        np.ascontiguousarray(
            embeddings,
            dtype=np.float32
        )
    )

    return index


def save_vector_store(
    index,
    embeddings,
    chunks,
    output_dir: Path,
    model_name: str
):

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    faiss.write_index(
        index,
        str(output_dir / "faiss.index")
    )

    np.save(
        output_dir / "embeddings.npy",
        embeddings
    )

    with open(
        output_dir / "chunks.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunks,
            file,
            indent=2,
            ensure_ascii=False
        )

    config = {
        "embedding_model": model_name,
        "embedding_dimension": int(embeddings.shape[1]),
        "similarity_metric": "cosine_similarity",
        "index_type": "IndexFlatIP",
        "normalized_embeddings": True,
        "total_chunks": len(chunks)
    }

    with open(
        output_dir / "embedding_config.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            config,
            file,
            indent=2
        )


def load_vector_store(vector_store_dir: Path):

    index_path = vector_store_dir / "faiss.index"
    chunks_path = vector_store_dir / "chunks.json"

    if not index_path.exists() or not chunks_path.exists():
        raise FileNotFoundError(
            "Vector store not found. Run Module 3 first."
        )

    index = faiss.read_index(
        str(index_path)
    )

    with open(
        chunks_path,
        "r",
        encoding="utf-8"
    ) as file:

        chunks = json.load(file)

    if index.ntotal != len(chunks):
        raise ValueError(
            "FAISS index and chunk metadata counts do not match."
        )

    return index, chunks