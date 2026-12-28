
from collections import defaultdict

from scripts.evaluation.rag_evaluation_cases import EVALUATION_CASES
from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.query_expander import expand_search_query
from src.helpdesk.retrieval_guard import has_sufficient_relevance


def main():
    print("\nNEURADESK - NON-ANSWER EVALUATION")
    print("=" * 75)

    retriever = HybridPolicyRetriever()

    cases = [
        case for case in EVALUATION_CASES
        if case["expected_behavior"] in ["ABSTAIN", "CLARIFY"]
    ]

    results = defaultdict(lambda: {"total": 0, "passed": 0})

    for case in cases:
        question = case["question"]
        expected = case["expected_behavior"]

        expanded_query = expand_search_query(question)
        chunks = retriever.search(expanded_query)

        sufficient = has_sufficient_relevance(chunks)

        if expected == "ABSTAIN":
            actual = "ANSWER" if sufficient else "ABSTAIN"
            passed = actual == "ABSTAIN"

        else:
            # Retrieval alone cannot determine whether clarification
            # is necessary. Record the evidence for manual review.
            actual = "REVIEW_CLARIFICATION"
            passed = None

        print(f"\nID: {case['id']}")
        print(f"Question: {question}")
        print(f"Expected: {expected}")
        print(f"Best reranker score: {chunks[0].get('rerank_score') if chunks else None}")
        print(f"Retrieval sufficient: {sufficient}")
        print(f"Evaluation: {actual}")

        if expected == "ABSTAIN":
            results[expected]["total"] += 1
            results[expected]["passed"] += int(passed)

    print("\n" + "=" * 75)
    print("ABSTENTION RESULTS")
    print("=" * 75)

    abstain = results["ABSTAIN"]

    if abstain["total"]:
        print(f"Correct abstentions: {abstain['passed']}/{abstain['total']}")
        print(f"Abstention accuracy: {abstain['passed'] / abstain['total']:.2%}")

    print("\nCLARIFICATION CASES")
    print("These require a separate clarification workflow evaluation.")
    print("Retrieval scores alone cannot establish correct clarification behavior.")

    print("\nEVALUATION COMPLETED")


if __name__ == "__main__":
    main()
