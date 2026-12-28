from pathlib import Path

# Project paths
PROJECT_ROOT = Path("/content/HelpDesk")

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
INTERIM_DATA_DIR = PROJECT_ROOT / "data" / "interim"

PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

POLICY_DATA_DIR = PROCESSED_DATA_DIR / "policies"

VECTOR_STORE_DIR = PROCESSED_DATA_DIR / "vector_store"


# Embedding configuration
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

EMBEDDING_BATCH_SIZE = 32


# Chunking configuration
CHUNK_SIZE = 500

CHUNK_OVERLAP = 75


# Retrieval configuration
TOP_K = 5


# Create directories if they don't exist
for directory in [
    RAW_DATA_DIR,
    INTERIM_DATA_DIR,
    PROCESSED_DATA_DIR,
    POLICY_DATA_DIR,
    VECTOR_STORE_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)