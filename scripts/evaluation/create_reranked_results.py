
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

        # Stage 1: Dense retrieval
        dense_results = retriever.dense_search(query)

        # Stage 2: Sparse retrieval
        sparse_results = retriever.sparse_search(query)

        # Preserve original retrieval ranks and scores
        dense_info = {
            item["index"]: {
                "dense_rank": rank,
                "dense_score": item["dense_score"]
            }
            for rank, item in enumerate(dense_results, start=1)
        }

        sparse_info = {
            item["index"]: {
                "bm25_rank": rank,
                "bm25_score": item["bm25_score"]
            }
            for rank, item in enumerate(sparse_results, start=1)
        }

        # Stage 3: Reciprocal Rank Fusion
        fused_results = retriever.reciprocal_rank_fusion(
            dense_results,
            sparse_results
        )

        # Stage 4: Cross-Encoder reranking
        reranked_results = retriever.rerank(
            query,
            fused_results
        )

        # Stage 5: Save final top 5
        for rank, chunk in enumerate(reranked_results, start=1):

            idx = chunk["_index"]

            result = {
                "query": query,
                "rank": rank,
                "chunk_id": chunk.get("chunk_id"),
                "document_name": chunk.get("document_name"),
                "section": chunk.get("section"),

                "dense_rank": dense_info.get(idx, {}).get("dense_rank"),
                "dense_score": dense_info.get(idx, {}).get("dense_score"),

                "bm25_rank": sparse_info.get(idx, {}).get("bm25_rank"),
                "bm25_score": sparse_info.get(idx, {}).get("bm25_score"),

                "rrf_score": chunk["rrf_score"],
                "rerank_score": chunk["rerank_score"],

                "text": chunk.get("text", "")
            }

            all_results.append(result)

            print(f"\nFinal Rank: {rank}")
            print("Document:", result["document_name"])
            print("Section:", result["section"])
            print("FAISS Rank:", result["dense_rank"])
            print("BM25 Rank:", result["bm25_rank"])
            print(f"RRF Score: {result['rrf_score']:.6f}")
            print(f"Cross-Encoder Score: {result['rerank_score']:.4f}")
            print("Content:", result["text"][:400])

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORTS_DIR / "reranked_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            all_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nE5 CROSS-ENCODER EVALUATION COMPLETED")
    print("Total results:", len(all_results))
    print("Saved:", output_file)


if __name__ == "__main__":
    main()
