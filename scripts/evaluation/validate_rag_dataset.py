from collections import Counter

from scripts.evaluation.rag_evaluation_cases import EVALUATION_CASES


def main():

    print("\nNEURADESK RAG DATASET VALIDATION")
    print("=" * 65)

    total = len(EVALUATION_CASES)

    ids = [case["id"] for case in EVALUATION_CASES]

    duplicate_ids = [
        case_id
        for case_id, count in Counter(ids).items()
        if count > 1
    ]

    categories = Counter(
        case["category"] for case in EVALUATION_CASES
    )

    behaviors = Counter(
        case["expected_behavior"] for case in EVALUATION_CASES
    )

    print(f"\nTotal evaluation cases: {total}")

    print("\nCategory distribution:")
    for category, count in categories.items():
        print(f"{category}: {count}")

    print("\nExpected behavior distribution:")
    for behavior, count in behaviors.items():
        print(f"{behavior}: {count}")

    print("\nValidation checks:")

    assert total == 45, "Expected exactly 45 cases."
    assert not duplicate_ids, f"Duplicate IDs found: {duplicate_ids}"

    for case in EVALUATION_CASES:

        assert case["id"]
        assert case["question"].strip()
        assert case["category"]
        assert case["expected_behavior"] in [
            "ANSWER",
            "ABSTAIN",
            "CLARIFY",
        ]

        assert isinstance(case["expected_documents"], list)

        if case["expected_behavior"] != "ANSWER":
            assert not case["expected_documents"]

    print("PASS: Exactly 45 cases")
    print("PASS: Unique case IDs")
    print("PASS: All required fields present")
    print("PASS: Valid expected behaviors")
    print("PASS: Non-answer cases have no expected documents")

    print("\nDATASET STRUCTURE VALIDATED")


if __name__ == "__main__":
    main()