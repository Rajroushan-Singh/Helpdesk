
import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.hybrid_retriever import HybridPolicyRetriever


def main():

    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5
    )

    queries = [
        "What should an employee do if their laptop is stolen?",
        "How can employees access the company VPN?",
        "What are the password requirements?",
        "What happens when an employee leaves the company?",
        "How should a security incident be reported?",
        "Which MFA methods are resistant to phishing?",
        "How do I enroll in multi-factor authentication?",
        "What should I do if I receive a phishing email?"
    ]

    for query in queries:

        print("\n" + "=" * 90)
        print("QUERY:", query)
        print("=" * 90)

        results = retriever.search(query)

        for rank, result in enumerate(results, start=1):

            print(f"\nRank: {rank}")
            print("Document:", result.get("document_name"))
            print("Section:", result.get("section"))
            print("Dense score:", result.get("dense_score"))
            print("BM25 score:", result.get("bm25_score"))
            print("RRF score:", result.get("rrf_score"))
            print("Rerank score:", result.get("rerank_score"))

            print("Content:")
            print(result["text"][:900])


if __name__ == "__main__":
    main()
