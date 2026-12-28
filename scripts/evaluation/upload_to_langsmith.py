import os
from collections import Counter

from dotenv import load_dotenv
from langsmith import Client

from scripts.evaluation.rag_evaluation_cases import EVALUATION_CASES


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv(override=True)

DATASET_NAME = "NeuraDesk RAG Evaluation"

client = Client()


# --------------------------------------------------
# 1. VALIDATE LOCAL DATASET
# --------------------------------------------------

print("\nValidating evaluation dataset...")

assert len(EVALUATION_CASES) == 45, "Expected exactly 45 cases."

case_ids = [case["id"] for case in EVALUATION_CASES]

assert len(case_ids) == len(set(case_ids)), "Duplicate case IDs found."

for case in EVALUATION_CASES:
    assert case["question"]
    assert case["expected_behavior"] in {"ANSWER", "ABSTAIN", "CLARIFY"}
    assert isinstance(case["expected_documents"], list)

print("Dataset validation successful.")

print("\nBehavior distribution:")
for behavior, count in Counter(
    case["expected_behavior"] for case in EVALUATION_CASES
).items():
    print(f"{behavior}: {count}")


# --------------------------------------------------
# 2. CREATE OR REUSE LANGSMITH DATASET
# --------------------------------------------------

existing_datasets = list(
    client.list_datasets(dataset_name=DATASET_NAME)
)

if existing_datasets:
    dataset = existing_datasets[0]
    print(f"\nUsing existing dataset: {DATASET_NAME}")
else:
    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description=(
            "45 manually curated NeuraDesk RAG evaluation cases "
            "covering answerable, abstention, and clarification scenarios."
        ),
    )
    print(f"\nCreated dataset: {DATASET_NAME}")


# --------------------------------------------------
# 3. FIND ALREADY UPLOADED CASES
# --------------------------------------------------

existing_examples = list(
    client.list_examples(dataset_id=dataset.id)
)

uploaded_ids = {
    example.metadata.get("case_id")
    for example in existing_examples
    if example.metadata
}

print(f"Already uploaded: {len(uploaded_ids)}")


# --------------------------------------------------
# 4. UPLOAD MISSING EXAMPLES
# --------------------------------------------------

uploaded_count = 0

for case in EVALUATION_CASES:

    if case["id"] in uploaded_ids:
        continue

    client.create_example(
        dataset_id=dataset.id,

        inputs={
            "question": case["question"],
        },

        outputs={
            "expected_behavior": case["expected_behavior"],
            "expected_documents": case["expected_documents"],
        },

        metadata={
            "case_id": case["id"],
            "category": case["category"],
        },
    )

    uploaded_count += 1

    print(f"Uploaded: {case['id']}")


# --------------------------------------------------
# 5. VERIFY UPLOAD
# --------------------------------------------------

final_examples = list(
    client.list_examples(dataset_id=dataset.id)
)

print("\n" + "=" * 55)
print("LANGSMITH DATASET UPLOAD COMPLETE")
print("=" * 55)

print(f"Dataset name: {DATASET_NAME}")
print(f"Dataset ID: {dataset.id}")
print(f"New examples uploaded: {uploaded_count}")
print(f"Total examples: {len(final_examples)}")

assert len(final_examples) == 45, (
    f"Expected 45 examples, found {len(final_examples)}"
)

print("\nAll 45 evaluation cases are available in LangSmith!")