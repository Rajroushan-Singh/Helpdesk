
import argparse
import json
import time
from datetime import datetime
from pathlib import Path

from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.llm_generator import GroqAnswerGenerator
from src.helpdesk.dspy_generator import DSPyAnswerGenerator
from src.helpdesk.query_expander import expand_search_query
from src.helpdesk.retrieval_guard import has_sufficient_relevance

from scripts.evaluation.rag_evaluation_cases import EVALUATION_CASES


BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "reports"
    / "generator_comparison_results.json"
)


def save_results(data):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False,
            default=lambda value: (
                value.item() if hasattr(value, "item") else str(value)
            )
        )


def load_results():
    if OUTPUT_FILE.exists():
        with OUTPUT_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    return {
        "project": "NeuraDesk",
        "evaluation_type": "Groq_vs_DSPy",
        "created_at": datetime.now().astimezone().isoformat(),
        "total_answer_cases": 35,
        "results": []
    }


def prepare_dataset(limit=None):
    print("\nPreparing generator evaluation dataset...")

    answer_cases = [
        case for case in EVALUATION_CASES
        if case["expected_behavior"] == "ANSWER"
    ]

    if limit:
        answer_cases = answer_cases[:limit]

    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5,
        rrf_constant=60
    )

    results = {
        "project": "NeuraDesk",
        "evaluation_type": "Groq_vs_DSPy",
        "created_at": datetime.now().astimezone().isoformat(),
        "total_answer_cases": len(answer_cases),
        "results": []
    }

    for index, case in enumerate(answer_cases, start=1):

        question = case["question"]

        print(f"\n[{index}/{len(answer_cases)}] {case['id']}")
        print(question)

        expanded_query = expand_search_query(question)

        retrieved_chunks = retriever.search(expanded_query)

        sufficient = (
            bool(retrieved_chunks)
            and has_sufficient_relevance(retrieved_chunks)
        )

        result = {
            "case_id": case["id"],
            "category": case["category"],
            "question": question,
            "expected_behavior": case["expected_behavior"],
            "expected_documents": case["expected_documents"],
            "expanded_query": expanded_query,
            "retrieval_status": (
                "SUFFICIENT_EVIDENCE"
                if sufficient
                else "INSUFFICIENT_EVIDENCE"
            ),
            "retrieved_chunk_count": len(retrieved_chunks),
            "retrieved_chunks": retrieved_chunks,
            "groq_answer": None,
            "dspy_answer": None,
            "groq_latency_seconds": None,
            "dspy_latency_seconds": None,
            "errors": {}
        }

        print(f"Retrieved chunks: {len(retrieved_chunks)}")
        print(f"Retrieval status: {result['retrieval_status']}")

        results["results"].append(result)

        # Save after every case.
        save_results(results)

    print("\nDataset preparation completed.")
    print(f"Saved to: {OUTPUT_FILE}")

    return results


def generate_answers(limit=None):

    if not OUTPUT_FILE.exists():
        print("Prepared dataset not found.")
        print("Run preparation first.")
        return

    with OUTPUT_FILE.open("r", encoding="utf-8") as file:
        results = json.load(file)

    eligible_cases = [
        result for result in results["results"]
        if result["retrieval_status"] == "SUFFICIENT_EVIDENCE"
    ]

    if limit:
        eligible_cases = eligible_cases[:limit]

    print(f"\nCases eligible for generation: {len(eligible_cases)}")

    # Initialize models only when generation is explicitly requested.
    groq_generator = GroqAnswerGenerator()
    dspy_generator = DSPyAnswerGenerator()

    for index, case in enumerate(eligible_cases, start=1):

        print("\n" + "=" * 80)
        print(f"[{index}/{len(eligible_cases)}] {case['case_id']}")
        print(case["question"])
        print("=" * 80)

        chunks = case["retrieved_chunks"]

        if not case["groq_answer"]:

            try:
                print("\nGenerating Groq answer...")

                start = time.perf_counter()

                answer = groq_generator.generate(
                    question=case["question"],
                    retrieved_chunks=chunks
                )

                latency = time.perf_counter() - start

                case["groq_answer"] = answer
                case["groq_latency_seconds"] = round(latency, 3)

                print(f"Groq latency: {latency:.3f}s")

            except Exception as error:
                case["errors"]["groq"] = str(error)
                print(f"Groq error: {error}")

            save_results(results)

        if not case["dspy_answer"]:

            try:
                print("\nGenerating DSPy answer...")

                start = time.perf_counter()

                answer = dspy_generator.generate(
                    question=case["question"],
                    retrieved_chunks=chunks
                )

                latency = time.perf_counter() - start

                case["dspy_answer"] = answer
                case["dspy_latency_seconds"] = round(latency, 3)

                print(f"DSPy latency: {latency:.3f}s")

            except Exception as error:
                case["errors"]["dspy"] = str(error)
                print(f"DSPy error: {error}")

            save_results(results)

        print("\nGroq:", case["groq_answer"])
        print("\nDSPy:", case["dspy_answer"])

    print("\nGeneration process completed.")
    print(f"Results saved to: {OUTPUT_FILE}")


def main():

    parser = argparse.ArgumentParser(
        description="NeuraDesk Groq vs DSPy evaluation"
    )

    parser.add_argument(
        "--generate",
        action="store_true",
        help="Generate answers using Groq and DSPy"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit the number of cases processed"
    )

    args = parser.parse_args()

    if args.generate:
        generate_answers(limit=args.limit)
    else:
        prepare_dataset(limit=args.limit)


if __name__ == "__main__":
    main()
