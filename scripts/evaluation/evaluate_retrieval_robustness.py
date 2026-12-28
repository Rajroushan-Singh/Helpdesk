from collections import defaultdict

from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.query_expander import expand_search_query
from src.helpdesk.retrieval_guard import has_sufficient_relevance

from scripts.evaluation.retrieval_robustness_cases import EVALUATION_CASES


def main():
    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5,
        rrf_constant=60,
    )

    category_results = defaultdict(lambda: {"passed": 0, "total": 0})

    total_passed = 0

    print("\nRETRIEVAL ROBUSTNESS EVALUATION")
    print("=" * 90)

    for index, case in enumerate(EVALUATION_CASES, start=1):
        question = case["question"]
        category = case["category"]
        expected_document = case["expected_document"]

        search_query = expand_search_query(question)
        chunks = retriever.search(search_query)

        accepted = has_sufficient_relevance(chunks)

        actual_document = (
            chunks[0].get("document_name")
            if chunks else None
        )

        best_score = (
            chunks[0].get("rerank_score")
            if chunks else None
        )

        passed = accepted and actual_document == expected_document

        category_results[category]["total"] += 1

        if passed:
            category_results[category]["passed"] += 1
            total_passed += 1

        print(f"\nCase {index}: {category}")
        print("Question:", question)
        print("Expected document:", expected_document)
        print("Retrieved document:", actual_document)
        print("Best reranker score:", best_score)
        print("Guard decision:", "ACCEPT" if accepted else "ABSTAIN")
        print("Result:", "PASS" if passed else "FAIL")

    print("\n" + "=" * 90)
    print("CATEGORY-WISE RESULTS")

    for category, result in category_results.items():
        accuracy = result["passed"] / result["total"] * 100

        print(
            f"{category}: "
            f"{result['passed']}/{result['total']} "
            f"({accuracy:.2f}%)"
        )

    print("\nOVERALL RESULTS")
    print(f"Correct retrievals: {total_passed}/{len(EVALUATION_CASES)}")
    print(
        f"Retrieval accuracy: "
        f"{total_passed / len(EVALUATION_CASES) * 100:.2f}%"
    )


if __name__ == "__main__":
    main()