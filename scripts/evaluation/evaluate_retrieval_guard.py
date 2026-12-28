from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.query_expander import expand_search_query
from src.helpdesk.retrieval_guard import has_sufficient_relevance


EVALUATION_CASES = [
    {
        "question": "What should an employee do if their company laptop is stolen?",
        "expected": "ACCEPT",
    },
    {
        "question": "What are the requirements for using the company VPN?",
        "expected": "ACCEPT",
    },
    {
        "question": "What are the company's password requirements?",
        "expected": "ACCEPT",
    },
    {
        "question": "What should an employee do after receiving a phishing email?",
        "expected": "ACCEPT",
    },
    {
        "question": "What details should I include when reporting a suspected security incident?",
        "expected": "ACCEPT",
    },
    {
        "question": "How many paid vacation days does an employee receive?",
        "expected": "ABSTAIN",
    },
]


def main():
    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5,
        rrf_constant=60,
    )

    correct = 0

    print("\nRETRIEVAL GUARD EVALUATION")
    print("=" * 80)

    for index, case in enumerate(EVALUATION_CASES, start=1):
        question = case["question"]
        expected = case["expected"]

        search_query = expand_search_query(question)
        chunks = retriever.search(search_query)

        actual = (
            "ACCEPT"
            if has_sufficient_relevance(chunks)
            else "ABSTAIN"
        )

        best_score = (
            chunks[0].get("rerank_score")
            if chunks else None
        )

        passed = actual == expected
        correct += int(passed)

        print(f"\nCase {index}: {question}")
        print("Expected:", expected)
        print("Actual:", actual)
        print("Best reranker score:", best_score)
        print("Top document:", chunks[0].get("document_name") if chunks else None)
        print("Result:", "PASS" if passed else "FAIL")

    print("\n" + "=" * 80)
    print(f"Correct decisions: {correct}/{len(EVALUATION_CASES)}")
    print(f"Decision accuracy: {correct / len(EVALUATION_CASES) * 100:.2f}%")


if __name__ == "__main__":
    main()