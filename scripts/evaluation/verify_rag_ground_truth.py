
from collections import defaultdict

from scripts.evaluation.rag_evaluation_cases import EVALUATION_CASES
from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.query_expander import expand_search_query


TOP_K = 5


def matches_expected_document(retrieved_id, expected_ids):
    """Match short IDs such as POL010 against full document IDs."""
    return any(
        retrieved_id == expected_id
        or retrieved_id.startswith(expected_id + "_")
        for expected_id in expected_ids
    )


def main():
    print("\nNEURADESK - RAG GROUND TRUTH VERIFICATION")
    print("=" * 75)

    retriever = HybridPolicyRetriever()

    answer_cases = [
        case for case in EVALUATION_CASES
        if case["expected_behavior"] == "ANSWER"
    ]

    category_results = defaultdict(lambda: {"total": 0, "passed": 0})
    passed_cases = 0
    failed_cases = []

    print(f"\nEvaluating {len(answer_cases)} answerable questions...")
    print(f"Retrieval depth: Top {TOP_K}\n")

    for case in answer_cases:
        case_id = case["id"]
        category = case["category"]
        question = case["question"]
        expected_ids = case["expected_documents"]

        expanded_query = expand_search_query(question)
        retrieved_chunks = retriever.search(expanded_query)[:TOP_K]

        retrieved_ids = [
            chunk["document_id"]
            for chunk in retrieved_chunks
        ]

        matched = any(
            matches_expected_document(doc_id, expected_ids)
            for doc_id in retrieved_ids
        )

        category_results[category]["total"] += 1

        if matched:
            passed_cases += 1
            category_results[category]["passed"] += 1
            status = "PASS"
        else:
            status = "FAIL"
            failed_cases.append({
                "id": case_id,
                "question": question,
                "expected": expected_ids,
                "retrieved": retrieved_ids,
                "top_score": (
                    retrieved_chunks[0].get("rerank_score")
                    if retrieved_chunks else None
                ),
            })

        print(f"[{status}] {case_id}: {question}")
        print(f"       Expected:  {expected_ids}")
        print(f"       Retrieved: {retrieved_ids}")

    total = len(answer_cases)

    print("\n" + "=" * 75)
    print("OVERALL RESULTS")
    print("=" * 75)

    print(f"Total questions: {total}")
    print(f"Passed: {passed_cases}")
    print(f"Failed: {total - passed_cases}")
    print(f"Recall@5: {passed_cases / total:.2%}")

    print("\nCATEGORY-WISE RESULTS")

    for category, result in sorted(category_results.items()):
        percentage = result["passed"] / result["total"]
        print(
            f"{category}: "
            f"{result['passed']}/{result['total']} "
            f"({percentage:.2%})"
        )

    if failed_cases:
        print("\nFAILED CASES")
        print("=" * 75)

        for case in failed_cases:
            print(f"\nID: {case['id']}")
            print(f"Question: {case['question']}")
            print(f"Expected: {case['expected']}")
            print(f"Retrieved: {case['retrieved']}")
            print(f"Top reranker score: {case['top_score']}")

    print("\nGROUND TRUTH VERIFICATION COMPLETED")


if __name__ == "__main__":
    main()
 