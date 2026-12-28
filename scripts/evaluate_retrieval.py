
import sys
import csv
import hashlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import (
    VECTOR_STORE_DIR,
    EMBEDDING_MODEL,
    TOP_K,
    REPORTS_DIR
)

from src.helpdesk.retriever import PolicyRetriever
from src.helpdesk.hybrid_retriever import HybridPolicyRetriever


QUERIES = [
    "What should an employee do if their laptop is stolen?",
    "How can employees access the company VPN?",
    "What are the password requirements?",
    "What happens when an employee leaves the company?",
    "How should a security incident be reported?",
    "Which MFA methods are resistant to phishing?"
]


def create_candidate_id(result):
    """Create a stable ID for matching the same chunk across retrievers."""

    content = "|".join([
        str(result.get("document_name", "")),
        str(result.get("section", "")),
        str(result.get("text", ""))
    ])

    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:12]


def main():

    print("Loading FAISS-only retriever...")

    faiss_retriever = PolicyRetriever(
        vector_store_dir=VECTOR_STORE_DIR,
        model_name=EMBEDDING_MODEL,
        top_k=5
    )

    print("Loading hybrid retriever...")

    hybrid_retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5
    )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORTS_DIR / "retrieval_evaluation_labels.csv"

    all_rows = []

    for query_number, query in enumerate(QUERIES, start=1):

        print("\n" + "=" * 80)
        print(f"QUERY {query_number}: {query}")
        print("=" * 80)

        faiss_results = faiss_retriever.search(query)
        hybrid_results = hybrid_retriever.search(query)

        # Store unique chunks retrieved by either system.
        candidates = {}

        for rank, result in enumerate(faiss_results[:5], start=1):

            candidate_id = create_candidate_id(result)

            if candidate_id not in candidates:
                candidates[candidate_id] = {
                    "query": query,
                    "candidate_id": candidate_id,
                    "document_name": result.get("document_name", ""),
                    "section": result.get("section", ""),
                    "text": result.get("text", ""),
                    "faiss_rank": "",
                    "faiss_score": "",
                    "hybrid_rank": "",
                    "dense_score": "",
                    "bm25_score": "",
                    "rrf_score": "",
                    "rerank_score": "",
                    "relevance": ""
                }

            candidates[candidate_id]["faiss_rank"] = rank
            candidates[candidate_id]["faiss_score"] = result.get("score", "")

        for rank, result in enumerate(hybrid_results[:5], start=1):

            candidate_id = create_candidate_id(result)

            if candidate_id not in candidates:
                candidates[candidate_id] = {
                    "query": query,
                    "candidate_id": candidate_id,
                    "document_name": result.get("document_name", ""),
                    "section": result.get("section", ""),
                    "text": result.get("text", ""),
                    "faiss_rank": "",
                    "faiss_score": "",
                    "hybrid_rank": "",
                    "dense_score": "",
                    "bm25_score": "",
                    "rrf_score": "",
                    "rerank_score": "",
                    "relevance": ""
                }

            candidates[candidate_id]["hybrid_rank"] = rank
            candidates[candidate_id]["dense_score"] = result.get("dense_score", "")
            candidates[candidate_id]["bm25_score"] = result.get("bm25_score", "")
            candidates[candidate_id]["rrf_score"] = result.get("rrf_score", "")
            candidates[candidate_id]["rerank_score"] = result.get("rerank_score", "")

        query_rows = list(candidates.values())
        all_rows.extend(query_rows)

        print("FAISS results:", len(faiss_results[:5]))
        print("Hybrid results:", len(hybrid_results[:5]))
        print("Unique chunks to judge:", len(query_rows))

    fieldnames = [
        "query",
        "candidate_id",
        "document_name",
        "section",
        "text",
        "faiss_rank",
        "faiss_score",
        "hybrid_rank",
        "dense_score",
        "bm25_score",
        "rrf_score",
        "rerank_score",
        "relevance"
    ]

    with open(output_file, "w", newline="", encoding="utf-8-sig") as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print("\n" + "=" * 80)
    print("EVALUATION DATASET CREATED")
    print("=" * 80)
    print("Total candidate rows:", len(all_rows))
    print("Output file:", output_file)
    print("\nNext: Open the CSV and fill the relevance column with 1 or 0.")


if __name__ == "__main__":
    main()
