import time

from dotenv import load_dotenv
from langsmith import evaluate

from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.query_expander import expand_search_query
from src.helpdesk.retrieval_guard import has_sufficient_relevance
from src.helpdesk.graphs.clarification_agent import run_clarification_agent


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv(override=True)

DATASET_NAME = "NeuraDesk RAG Evaluation"

# Initialize retriever only once.
retriever = HybridPolicyRetriever(
    candidate_k=20,
    top_k=5,
    rrf_constant=60,
)

print("\nNeuraDesk evaluation components initialized.")


# --------------------------------------------------
# 1. TARGET FUNCTION
# --------------------------------------------------

def predict(inputs: dict) -> dict:

    question = inputs["question"]

    start_time = time.perf_counter()

    # Query expansion
    expanded_query = expand_search_query(question)

    # Hybrid retrieval
    retrieved_chunks = retriever.search(expanded_query)

    # Retrieval relevance guard
    sufficient_evidence = has_sufficient_relevance(
        retrieved_chunks
    )

    # Clarification agent
    clarification_output = run_clarification_agent({
        "subject": "",
        "description": question,
    })

    clarification_result = clarification_output.get(
        "clarification_result"
    )

    clarification_required = bool(clarification_result)

    latency = time.perf_counter() - start_time

    return {
        "original_question": question,
        "expanded_query": expanded_query,

        "retrieved_document_ids": [
            chunk["document_id"]
            for chunk in retrieved_chunks
        ],

        "rerank_scores": [
            chunk.get("rerank_score")
            for chunk in retrieved_chunks
        ],

        "sufficient_evidence": sufficient_evidence,

        "clarification_required": clarification_required,

        "clarification_result": clarification_result,

        "latency_seconds": round(latency, 4),
    }


# --------------------------------------------------
# 2. CUSTOM EVALUATOR
# --------------------------------------------------

def evaluate_case(run, example):

    outputs = run.outputs or {}
    reference = example.outputs or {}

    expected_behavior = reference["expected_behavior"]

    results = []

    # ----------------------------------------------
    # ANSWER CASES
    # ----------------------------------------------

    if expected_behavior == "ANSWER":

        expected_documents = reference.get(
            "expected_documents", []
        )

        retrieved_documents = outputs.get(
            "retrieved_document_ids", []
        )

        # Convert POL014_Password_Policy to POL014.
        retrieved_ids = {
            str(doc_id).split("_")[0]
            for doc_id in retrieved_documents
        }

        matched_documents = (
            set(expected_documents) & retrieved_ids
        )

        recall_at_5 = (
            len(matched_documents) / len(expected_documents)
            if expected_documents else 0.0
        )

        results.append({
            "key": "recall_at_5",
            "score": recall_at_5,
            "comment": (
                f"Expected: {expected_documents}; "
                f"Retrieved: {retrieved_documents}"
            ),
        })

        results.append({
            "key": "answer_retrieval_accepted",
            "score": bool(outputs.get("sufficient_evidence")),
        })

    # ----------------------------------------------
    # ABSTENTION CASES
    # ----------------------------------------------

    elif expected_behavior == "ABSTAIN":

        abstained = not outputs.get(
            "sufficient_evidence", False
        )

        results.append({
            "key": "abstention_accuracy",
            "score": abstained,
        })

    # ----------------------------------------------
    # CLARIFICATION CASES
    # ----------------------------------------------

    elif expected_behavior == "CLARIFY":

        clarification_correct = outputs.get(
            "clarification_required", False
        )

        results.append({
            "key": "clarification_accuracy",
            "score": bool(clarification_correct),
        })

    # ----------------------------------------------
    # LATENCY
    # ----------------------------------------------

    results.append({
        "key": "retrieval_latency_seconds",
        "score": outputs.get("latency_seconds", 0.0),
    })

    return results


# --------------------------------------------------
# 3. RUN LANGSMITH EXPERIMENT
# --------------------------------------------------

if __name__ == "__main__":

    print("\nStarting LangSmith evaluation...")

    results = evaluate(
        predict,
        data=DATASET_NAME,
        evaluators=[evaluate_case],
        experiment_prefix="neuradesk-rag-retrieval-v1",
        metadata={
            "project": "NeuraDesk",
            "evaluation_type": "retrieval_only",
            "dataset_size": 45,
            "llm_calls": False,
        },
        max_concurrency=1,
    )

    print("\n" + "=" * 60)
    print("NEURADESK LANGSMITH EXPERIMENT COMPLETED")
    print("=" * 60)

    print(results)