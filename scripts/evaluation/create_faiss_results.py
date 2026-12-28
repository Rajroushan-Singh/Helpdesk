
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import (
    REPORTS_DIR,
    VECTOR_STORE_DIR,
    EMBEDDING_MODEL
)

from src.helpdesk.retriever import PolicyRetriever


QUERIES = [
    "What should an employee do if their laptop is stolen?",
    "How can employees access the company VPN?",
    "What are the password requirements?",
    "What happens when an employee leaves the company?",
    "How should a security incident be reported?",
    "Which MFA methods are resistant to phishing?"
]


def main():
    print("Initializing FAISS retriever...")

    retriever = PolicyRetriever(
        vector_store_dir=VECTOR_STORE_DIR,
        model_name=EMBEDDING_MODEL
    )

    results = []

    for query in QUERIES:
        print("\n" + "=" * 80)
        print("QUERY:", query)
        print("=" * 80)

        retrieved = retriever.search(query, top_k=5)

        for rank, item in enumerate(retrieved, start=1):
            result = {
                "query": query,
                "rank": rank,
                "chunk_id": item.get("chunk_id"),
                "document_name": item.get("document_name"),
                "section": item.get("section"),
                "score": float(item.get("score", 0)),
                "text": item.get("text", "")
            }

            results.append(result)

            print(f"\nRank: {rank}")
            print("Document:", result["document_name"])
            print("Section:", result["section"])
            print(f"FAISS Score: {result['score']:.4f}")
            print("Content:", result["text"][:400])

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORTS_DIR / "faiss_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 80)
    print("FAISS EVALUATION COMPLETED")
    print("=" * 80)
    print("Total queries:", len(QUERIES))
    print("Total retrieved chunks:", len(results))
    print("Results saved to:", output_file)


if __name__ == "__main__":
    main()
