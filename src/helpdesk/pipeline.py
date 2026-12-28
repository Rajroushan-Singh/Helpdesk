import pandas as pd
from transformers import AutoTokenizer

from config.settings import (
    POLICY_DATA_DIR,
    VECTOR_STORE_DIR,
    EMBEDDING_MODEL,
    EMBEDDING_BATCH_SIZE,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

from .chunker import create_chunks
from .embedder import TextEmbedder
from .vector_store import (
    build_faiss_index,
    save_vector_store
)


def run_module3():

    print("\n" + "=" * 65)
    print("HELPDESK - MODULE 3")
    print("CHUNKING + EMBEDDINGS + FAISS")
    print("=" * 65)

    if not POLICY_DATA_DIR.exists():
        raise FileNotFoundError(
            f"Policy directory not found: {POLICY_DATA_DIR}"
        )

    policy_files = sorted(
        POLICY_DATA_DIR.glob("*.md")
    )

    if not policy_files:
        raise FileNotFoundError(
            "No Markdown policy files found."
        )

    print(f"\nPolicies found: {len(policy_files)}")

    # 1. Load tokenizer
    print("\n[1/4] Loading tokenizer...")

    tokenizer = AutoTokenizer.from_pretrained(
        EMBEDDING_MODEL
    )

    model_limit = tokenizer.model_max_length

    if model_limit > 10000:
        model_limit = 256

    if CHUNK_SIZE > model_limit:
        raise ValueError(
            f"CHUNK_SIZE ({CHUNK_SIZE}) exceeds "
            f"the tokenizer limit ({model_limit})."
        )

    # 2. Chunk documents
    print("\n[2/4] Chunking documents...")

    all_chunks = []
    document_statistics = []

    for file_path in policy_files:

        document_chunks = create_chunks(
            file_path=file_path,
            tokenizer=tokenizer,
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )

        all_chunks.extend(document_chunks)

        document_statistics.append({
            "document_name": file_path.stem,
            "category": (
                document_chunks[0]["category"]
                if document_chunks
                else "Unknown"
            ),
            "chunk_count": len(document_chunks),
            "total_tokens": sum(
                chunk["token_count"]
                for chunk in document_chunks
            )
        })

        print(
            f"{file_path.name}: "
            f"{len(document_chunks)} chunks"
        )

    if not all_chunks:
        raise ValueError(
            "No chunks were generated."
        )

    print(f"\nTotal chunks: {len(all_chunks)}")

    # 3. Generate embeddings
    print("\n[3/4] Generating embeddings...")

    embedder = TextEmbedder(
        model_name=EMBEDDING_MODEL,
        batch_size=EMBEDDING_BATCH_SIZE
    )

    texts = [
        chunk["text"]
        for chunk in all_chunks
    ]

    embeddings = embedder.encode_documents(
        texts
    )

    print(
        f"Embedding shape: {embeddings.shape}"
    )

    # 4. Build and save FAISS
    print("\n[4/4] Building FAISS index...")

    index = build_faiss_index(
        embeddings
    )

    save_vector_store(
        index=index,
        embeddings=embeddings,
        chunks=all_chunks,
        output_dir=VECTOR_STORE_DIR,
        model_name=EMBEDDING_MODEL
    )

    # Export metadata separately.
    metadata = [
        {
            key: value
            for key, value in chunk.items()
            if key != "text"
        }
        for chunk in all_chunks
    ]

    pd.DataFrame(metadata).to_csv(
        VECTOR_STORE_DIR / "chunk_metadata.csv",
        index=False
    )

    pd.DataFrame(document_statistics).to_csv(
        VECTOR_STORE_DIR / "document_statistics.csv",
        index=False
    )

    # Summary
    token_counts = [
        chunk["token_count"]
        for chunk in all_chunks
    ]

    print("\n" + "=" * 65)
    print("MODULE 3 COMPLETED")
    print("=" * 65)

    print(f"Documents: {len(policy_files)}")
    print(f"Chunks: {len(all_chunks)}")
    print(f"Embedding dimension: {embeddings.shape[1]}")
    print(f"FAISS vectors: {index.ntotal}")
    print(f"Maximum chunk tokens: {max(token_counts)}")
    print(f"Minimum chunk tokens: {min(token_counts)}")
    print(f"Output: {VECTOR_STORE_DIR}")

    return {
        "documents": len(policy_files),
        "chunks": len(all_chunks),
        "embedding_dimension": int(embeddings.shape[1]),
        "vector_count": int(index.ntotal),
        "max_chunk_tokens": max(token_counts)
    }