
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


def main():

    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5,
        rrf_constant=60
    )

    all_results = []

    for query in QUERIES:

        print("\n" + "=" * 80)
        print("QUERY:", query)
        print("=" * 80)

        dense_results = retriever.dense_search(query)
        sparse_results = retriever.sparse_search(query)

        fused_results = retriever.reciprocal_rank_fusion(
            dense_results,
            sparse_results
        )

        for rank, (idx, rrf_score) in enumerate(
            fused_results[:5],
            start=1
        ):

            chunk = retriever.chunks[idx]

            result = {
                "query": query,
                "rank": rank,
                "chunk_id": chunk.get("chunk_id"),
                "document_name": chunk.get("document_name"),
                "section": chunk.get("section"),
                "rrf_score": float(rrf_score),
                "text": chunk.get("text", "")
            }

            all_results.append(result)

            print(f"\nRank: {rank}")
            print("Document:", result["document_name"])
            print("Section:", result["section"])
            print(f"RRF Score: {result['rrf_score']:.6f}")
            print("Content:", result["text"][:400])

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORTS_DIR / "rrf_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            all_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nE4 RRF EVALUATION COMPLETED")
    print("Total results:", len(all_results))
    print("Saved:", output_file)


if __name__ == "__main__":
    main()
