
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import REPORTS_DIR
from src.helpdesk.hybrid_retriever import HybridPolicyRetriever


QUERIES = [
    "What should an employee do if their laptop is stolen?",
    "How can employees access the company VPN?",
    "What are the password requirements?",
    "What happens when an employee leaves the company?",
    "How should a security incident be reported?",
    "Which MFA methods are resistant to phishing?"
]


def merge_candidates(dense_results, sparse_results):
    """
    Alternately merge dense and sparse rankings.
    Remove duplicate chunk indices.
    No RRF or Cross-Encoder is applied.
    """
    merged = []
    seen = set()

    max_length = max(
        len(dense_results),
        len(sparse_results)
    )

    for i in range(max_length):
        for result_list in (dense_results, sparse_results):

            if i >= len(result_list):
                continue

            result = result_list[i]
            idx = result["index"]

            if idx not in seen:
                merged.append(idx)
                seen.add(idx)

    return merged


def main():
    print("Initializing hybrid retriever...")

    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5
    )

    all_results = []

    for query in QUERIES:

        print("\n" + "=" * 80)
        print("QUERY:", query)
        print("=" * 80)

        dense_results = retriever.dense_search(query)
        sparse_results = retriever.sparse_search(query)

        dense_ranks = {
            item["index"]: rank
            for rank, item in enumerate(dense_results, start=1)
        }

        sparse_ranks = {
            item["index"]: rank
            for rank, item in enumerate(sparse_results, start=1)
        }

        dense_scores = {
            item["index"]: item["dense_score"]
            for item in dense_results
        }

        sparse_scores = {
            item["index"]: item["bm25_score"]
            for item in sparse_results
        }

        merged_indices = merge_candidates(
            dense_results,
            sparse_results
        )

        for rank, idx in enumerate(merged_indices[:5], start=1):

            chunk = retriever.chunks[idx]

            result = {
                "query": query,
                "rank": rank,
                "chunk_id": chunk.get("chunk_id"),
                "document_name": chunk.get("document_name"),
                "section": chunk.get("section"),
                "dense_rank": dense_ranks.get(idx),
                "dense_score": dense_scores.get(idx),
                "bm25_rank": sparse_ranks.get(idx),
                "bm25_score": sparse_scores.get(idx),
                "text": chunk.get("text", "")
            }

            all_results.append(result)

            print(f"\nRank: {rank}")
            print("Document:", result["document_name"])
            print("Section:", result["section"])
            print("FAISS rank:", result["dense_rank"])
            print("FAISS score:", result["dense_score"])
            print("BM25 rank:", result["bm25_rank"])
            print("BM25 score:", result["bm25_score"])
            print("Content:", result["text"][:400])

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORTS_DIR / "hybrid_candidates_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            all_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 80)
    print("E3 HYBRID CANDIDATE EVALUATION COMPLETED")
    print("=" * 80)
    print("Queries:", len(QUERIES))
    print("Retrieved results:", len(all_results))
    print("Saved:", output_file)


if __name__ == "__main__":
    main()
