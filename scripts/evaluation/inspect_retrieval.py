from src.helpdesk.hybrid_retriever import HybridPolicyRetriever


QUESTIONS = [
    "What should an employee do if their company laptop is stolen?",
    "What are the requirements for using the company VPN?",
    "What are the company's password requirements?",
    "What should an employee do after receiving a phishing email?",
    "How many paid vacation days does an employee receive?",
]


def main():
    print("INITIALIZING HYBRID RETRIEVER...")

    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5,
        rrf_constant=60
    )

    for number, question in enumerate(QUESTIONS, start=1):
        print("\n" + "=" * 90)
        print(f"QUESTION {number}: {question}")
        print("=" * 90)

        results = retriever.search(question)

        if not results:
            print("No chunks retrieved.")
            continue

        for rank, chunk in enumerate(results, start=1):
            print(f"\n--- RESULT {rank} ---")
            print(f"Document: {chunk.get('document_name')}")
            print(f"Section: {chunk.get('section')}")
            print(f"RRF Score: {chunk.get('rrf_score')}")
            print(f"Rerank Score: {chunk.get('rerank_score')}")
            print(f"Dense Score: {chunk.get('dense_score')}")
            print(f"BM25 Score: {chunk.get('bm25_score')}")
            print(f"Text:\n{chunk.get('text')}")


if __name__ == "__main__":
    main()
