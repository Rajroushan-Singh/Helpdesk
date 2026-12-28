import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import (
    VECTOR_STORE_DIR,
    EMBEDDING_MODEL,
    TOP_K
)

from src.helpdesk.retriever import PolicyRetriever


def main():

    retriever = PolicyRetriever(
        vector_store_dir=VECTOR_STORE_DIR,
        model_name=EMBEDDING_MODEL,
        top_k=TOP_K
    )

    queries = [
        "What should an employee do if their laptop is stolen?",
        "How can employees access the company VPN?",
        "What are the password requirements?",
        "What happens when an employee leaves the company?",
        "How should a security incident be reported?",
        "Which MFA methods are resistant to phishing?"
    ]

    for query in queries:

        print("\n" + "=" * 80)
        print("QUERY:", query)
        print("=" * 80)

        results = retriever.search(query)

        for rank, result in enumerate(results, start=1):

            print(f"\nRank: {rank}")
            print(f"Score: {result['score']:.4f}")
            print(f"Document: {result['document_name']}")
            print(f"Section: {result['section']}")
            print(f"Content:\n{result['text'][:500]}")


if __name__ == "__main__":
    main()