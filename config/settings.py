from pathlib import Path

# Automatically identifies the HelpDesk project root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"

PROCESSED_DATA_DIR = DATA_DIR / "processed"
POLICY_DATA_DIR = PROCESSED_DATA_DIR / "policies"
REPORTS_DIR = PROCESSED_DATA_DIR / "reports"
VECTOR_STORE_DIR = PROCESSED_DATA_DIR / "vector_store"

# Embedding model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_BATCH_SIZE = 32

# Chunking
CHUNK_SIZE = 220
CHUNK_OVERLAP = 40

# Retrieval
TOP_K = 5

VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)