
import os
import json
import asyncio
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from openai import AsyncOpenAI

from ragas.llms import llm_factory
from ragas.embeddings import HuggingFaceEmbeddings
from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)

from src.helpdesk.rag_pipeline import HelpDeskRAGPipeline
from config.settings import EMBEDDING_MODEL
from scripts.evaluation.ragas_dataset import EVALUATION_DATASET


# --------------------------------------------------
# PATH CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "reports"
)

REPORT_PATH = REPORT_DIR / "ragas_evaluation.json"

CACHE_PATH = REPORT_DIR / "ragas_response_cache.json"


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in .env")

if not GROQ_MODEL:
    raise ValueError("GROQ_MODEL is missing in .env")


# --------------------------------------------------
# RESPONSE CACHE
# --------------------------------------------------

def load_response_cache():

    if not CACHE_PATH.exists():
        return {}

    with open(CACHE_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    return {
        item["question"]: item
        for item in data
        if item.get("question") and item.get("answer")
    }


def save_response_cache(cache):

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    with open(CACHE_PATH, "w", encoding="utf-8") as file:
        json.dump(
            list(cache.values()),
            file,
            indent=4,
            ensure_ascii=False
        )


# --------------------------------------------------
# INITIALIZE RAGAS EVALUATORS
# --------------------------------------------------

def initialize_evaluators():

    print("\nInitializing Groq RAGAS evaluators...")

    client = AsyncOpenAI(
        api_key=GROQ_API_KEY,
        base_url="https://api.groq.com/openai/v1"
    )

    evaluator_llm = llm_factory(
        GROQ_MODEL,
        client=client,
        max_tokens=4096,
        temperature=0.0
    )

    evaluator_embeddings = HuggingFaceEmbeddings(
        model=EMBEDDING_MODEL,
        device="cpu",
        normalize_embeddings=True
    )

    metrics = {
        "faithfulness": Faithfulness(
            llm=evaluator_llm
        ),

        "answer_relevancy": AnswerRelevancy(
            llm=evaluator_llm,
            embeddings=evaluator_embeddings
        ),

        "context_precision": ContextPrecision(
            llm=evaluator_llm
        ),

        "context_recall": ContextRecall(
            llm=evaluator_llm
        )
    }

    print("Groq RAGAS evaluators initialized.")

    return metrics, client


# --------------------------------------------------
# COLLECT RAG RESPONSES
# --------------------------------------------------

def collect_rag_responses():

    print("\nChecking saved RAG responses...")

    cache = load_response_cache()

    print(f"Loaded {len(cache)} cached responses.")

    missing_items = [
        item for item in EVALUATION_DATASET
        if item["question"] not in cache
    ]

    print(f"Responses remaining: {len(missing_items)}")

    pipeline = None

    if missing_items:
        print("\nInitializing HelpDesk RAG Pipeline...")
        pipeline = HelpDeskRAGPipeline()

    for index, item in enumerate(EVALUATION_DATASET, start=1):

        question = item["question"]
        reference = item["reference_answer"].strip()

        if not reference:
            raise ValueError(
                f"Reference answer is empty: {question}"
            )

        if question in cache:
            print(f"\nCACHE HIT: Question {index}")
            continue

        print("\n" + "=" * 80)
        print(f"GENERATING RESPONSE {index}/{len(EVALUATION_DATASET)}")
        print("=" * 80)

        print("Question:", question)

        retrieved_chunks = pipeline.retriever.search(question)

        contexts = [
            chunk.get("text", "")
            for chunk in retrieved_chunks
            if chunk.get("text")
        ]

        if contexts:

            answer = pipeline.generator.generate(
                question=question,
                retrieved_chunks=retrieved_chunks
            )

        else:

            answer = (
                "I could not find relevant information in the "
                "available IT policies."
            )

        if not answer or not answer.strip():
            raise ValueError(f"Empty answer for: {question}")

        cache[question] = {
            "question": question,
            "reference": reference,
            "answer": answer,
            "contexts": contexts,
            "generation_model": GROQ_MODEL
        }

        # Save after each successful generation.
        save_response_cache(cache)

        print("\nGenerated Answer:")
        print(answer)

        print("\nResponse saved to cache.")

    return [
        cache[item["question"]]
        for item in EVALUATION_DATASET
    ]


# --------------------------------------------------
# EVALUATE ONE QUESTION
# --------------------------------------------------

async def evaluate_record(record, metrics):

    question = record["question"]
    answer = record["answer"]
    contexts = record["contexts"]
    reference = record["reference"]

    metric_arguments = {
        "faithfulness": {
            "user_input": question,
            "response": answer,
            "retrieved_contexts": contexts
        },

        "answer_relevancy": {
            "user_input": question,
            "response": answer
        },

        "context_precision": {
            "user_input": question,
            "retrieved_contexts": contexts,
            "reference": reference
        },

        "context_recall": {
            "user_input": question,
            "retrieved_contexts": contexts,
            "reference": reference
        }
    }

    results = {}

    for metric_name, metric in metrics.items():

        print(f"\nCalculating {metric_name}...")

        try:

            result = await metric.ascore(
                **metric_arguments[metric_name]
            )

            results[metric_name] = {
                "score": float(result.value),
                "reason": getattr(result, "reason", None)
            }

            print(f"{metric_name}: {result.value:.4f}")

        except Exception as error:

            print(f"ERROR calculating {metric_name}: {error}")

            results[metric_name] = {
                "score": None,
                "error": str(error)
            }

    return results


# --------------------------------------------------
# MAIN EVALUATION
# --------------------------------------------------

async def run_evaluation():

    if not EVALUATION_DATASET:
        raise ValueError("Evaluation dataset is empty.")

    print("\n" + "=" * 80)
    print("NEURADESK - RAGAS EVALUATION")
    print("=" * 80)

    # Collect responses first.
    records = collect_rag_responses()

    # Initialize evaluators.
    metrics, client = initialize_evaluators()

    evaluation_results = []

    try:

        for index, record in enumerate(records, start=1):

            print("\n" + "-" * 80)
            print(f"SCORING QUESTION {index}/{len(records)}")
            print("-" * 80)

            scores = await evaluate_record(record, metrics)

            evaluation_results.append({
                "question": record["question"],
                "reference_answer": record["reference"],
                "generated_answer": record["answer"],
                "retrieved_contexts": record["contexts"],
                "scores": scores
            })

    finally:
        client.close()

    # Calculate averages.
    metric_names = [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]

    average_scores = {}

    for metric_name in metric_names:

        valid_scores = [
            item["scores"][metric_name]["score"]
            for item in evaluation_results
            if item["scores"][metric_name]["score"] is not None
        ]

        average_scores[metric_name] = {
            "average": (
                sum(valid_scores) / len(valid_scores)
                if valid_scores else None
            ),
            "successful_evaluations": len(valid_scores),
            "total_evaluations": len(evaluation_results)
        }

    # Final report.
    report = {
        "project": "NeuraDesk",
        "evaluation_date": datetime.now(timezone.utc).isoformat(),
        "ragas_version": "0.4.4",
        "generation_model": GROQ_MODEL,
        "evaluation_model": GROQ_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "total_questions": len(evaluation_results),
        "average_scores": average_scores,
        "individual_results": evaluation_results
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Display summary.
    print("\n" + "=" * 80)
    print("RAGAS EVALUATION SUMMARY")
    print("=" * 80)

    for metric_name, data in average_scores.items():

        score = data["average"]

        if score is not None:
            print(
                f"{metric_name}: {score:.4f} "
                f"({data['successful_evaluations']}/"
                f"{data['total_evaluations']})"
            )
        else:
            print(f"{metric_name}: Not available")

    print("\nEvaluation report saved to:")
    print(REPORT_PATH)


if __name__ == "__main__":
    asyncio.run(run_evaluation())
