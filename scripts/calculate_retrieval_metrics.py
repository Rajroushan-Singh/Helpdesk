
import os
import json
import asyncio
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from google import genai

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

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env")


# --------------------------------------------------
# EVALUATION CONFIGURATION
# --------------------------------------------------

REQUEST_DELAY_SECONDS = 12
MAX_RETRIES = 2


# --------------------------------------------------
# CACHE MANAGEMENT
# --------------------------------------------------

def load_response_cache():

    if not CACHE_PATH.exists():
        print("\nNo response cache found. Starting fresh.")
        return {}

    try:
        with open(
            CACHE_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            cache_data = json.load(file)

        records = cache_data.get("records", [])

        cache = {
            record["question"]: record
            for record in records
            if record.get("question")
            and record.get("answer")
            and isinstance(record.get("contexts"), list)
        }

        print(
            f"\nLoaded {len(cache)} cached responses."
        )

        return cache

    except (json.JSONDecodeError, OSError, KeyError) as error:

        raise RuntimeError(
            f"Could not read response cache: {error}. "
            "Inspect or rename the cache file before continuing."
        ) from error


def save_response_cache(cache):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    cache_data = {
        "project": "NeuraDesk",
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "answer_generation_model": os.getenv("GROQ_MODEL"),
        "records": list(cache.values())
    }

    temporary_path = CACHE_PATH.with_suffix(".tmp")

    with open(
        temporary_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            cache_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    temporary_path.replace(CACHE_PATH)


# --------------------------------------------------
# COLLECT OR REUSE RAG RESPONSES
# --------------------------------------------------

def collect_rag_responses():

    print("\nChecking saved RAG responses...")

    cache = load_response_cache()

    missing_items = []

    for item in EVALUATION_DATASET:

        question = item["question"]
        reference = item["reference_answer"].strip()

        cached_record = cache.get(question)

        # Reuse only if the reference answer is unchanged.
        if (
            cached_record
            and cached_record.get("reference") == reference
        ):

            print(f"CACHE HIT: {question}")

        else:

            print(f"CACHE MISS: {question}")
            missing_items.append(item)

    # Initialize Groq pipeline only if answers are missing.
    if missing_items:

        print(
            f"\nGenerating {len(missing_items)} missing responses..."
        )

        pipeline = HelpDeskRAGPipeline()

        for index, item in enumerate(missing_items, start=1):

            question = item["question"]
            reference = item["reference_answer"].strip()

            print("\n" + "=" * 80)
            print(
                f"GENERATING RESPONSE {index}/{len(missing_items)}"
            )
            print("=" * 80)

            print("Question:", question)

            retrieved_chunks = pipeline.retriever.search(
                question
            )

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

            record = {
                "question": question,
                "reference": reference,
                "answer": answer,
                "contexts": contexts
            }

            # Save immediately after each generated answer.
            cache[question] = record

            save_response_cache(cache)

            print("\nGenerated Answer:")
            print(answer)

            print("\nResponse saved to cache.")

    else:

        print(
            "\nAll responses are already cached. "
            "Groq will not be called."
        )

    # Return records in the original dataset order.
    evaluation_records = []

    for item in EVALUATION_DATASET:

        question = item["question"]
        reference = item["reference_answer"].strip()

        record = cache.get(question)

        if not record:
            raise RuntimeError(
                f"Response missing from cache: {question}"
            )

        if record.get("reference") != reference:
            raise RuntimeError(
                f"Reference mismatch for question: {question}"
            )

        evaluation_records.append(record)

    return evaluation_records


# --------------------------------------------------
# INITIALIZE GEMINI EVALUATORS
# --------------------------------------------------

def initialize_evaluators():

    print("\nInitializing RAGAS evaluators using Gemini...")

    client = genai.Client(
        api_key=GEMINI_API_KEY
    )

    evaluator_llm = llm_factory(
        GEMINI_MODEL,
        provider="google",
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

    print("RAGAS evaluators initialized successfully.")
    print("Evaluation model:", GEMINI_MODEL)

    return metrics, client


# --------------------------------------------------
# RETRY CONFIGURATION
# --------------------------------------------------

def is_retryable_error(error):

    message = str(error).lower()

    retryable_indicators = [
        "429",
        "rate limit",
        "resource_exhausted",
        "503",
        "service unavailable",
        "504"
    ]

    return any(
        indicator in message
        for indicator in retryable_indicators
    )


# --------------------------------------------------
# EVALUATE ONE QUESTION
# --------------------------------------------------

async def evaluate_record(record, metrics):

    question = record["question"]
    answer = record["answer"]
    contexts = record["contexts"]
    reference = record["reference"]

    results = {}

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

    for metric_name, metric in metrics.items():

        print(f"\nCalculating {metric_name}...")

        for attempt in range(MAX_RETRIES + 1):

            try:

                result = await metric.ascore(
                    **metric_arguments[metric_name]
                )

                results[metric_name] = {
                    "score": float(result.value),
                    "reason": getattr(result, "reason", None)
                }

                print(
                    f"{metric_name}: {result.value:.4f}"
                )

                break

            except Exception as error:

                print(
                    f"ERROR calculating {metric_name}: {error}"
                )

                if (
                    is_retryable_error(error)
                    and attempt < MAX_RETRIES
                ):

                    wait_time = 30 * (attempt + 1)

                    print(
                        f"Retrying in {wait_time} seconds..."
                    )

                    await asyncio.sleep(wait_time)

                else:

                    results[metric_name] = {
                        "score": None,
                        "error": str(error)
                    }

                    break

        await asyncio.sleep(REQUEST_DELAY_SECONDS)

    return results


# --------------------------------------------------
# CALCULATE AVERAGE SCORES
# --------------------------------------------------

def calculate_average_scores(evaluation_results):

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
            if (
                item["scores"].get(metric_name) is not None
                and item["scores"][metric_name].get("score") is not None
            )
        ]

        successful = len(valid_scores)
        total = len(evaluation_results)

        average_scores[metric_name] = {
            "average": (
                sum(valid_scores) / successful
                if successful
                else None
            ),
            "successful_evaluations": successful,
            "total_evaluations": total,
            "complete": successful == total
        }

    return average_scores


# --------------------------------------------------
# MAIN EVALUATION
# --------------------------------------------------

async def run_evaluation():

    if not EVALUATION_DATASET:
        raise ValueError("Evaluation dataset is empty.")

    print("\n" + "=" * 80)
    print("NEURADESK - RAGAS EVALUATION")
    print("=" * 80)

    # Step 1: Generate missing answers or reuse cache.
    records = collect_rag_responses()

    # Step 2: Initialize Gemini only after responses exist.
    metrics, gemini_client = initialize_evaluators()

    try:

        evaluation_results = []

        for index, record in enumerate(records, start=1):

            print("\n" + "-" * 80)
            print(
                f"SCORING QUESTION {index}/{len(records)}"
            )
            print("-" * 80)

            scores = await evaluate_record(
                record,
                metrics
            )

            evaluation_results.append({
                "question": record["question"],
                "reference_answer": record["reference"],
                "generated_answer": record["answer"],
                "retrieved_contexts": record["contexts"],
                "scores": scores
            })

        # Step 3: Calculate averages.
        average_scores = calculate_average_scores(
            evaluation_results
        )

        # Step 4: Build report.
        report = {
            "project": "NeuraDesk",
            "evaluation_date": datetime.now(
                timezone.utc
            ).isoformat(),
            "ragas_version": "0.4.4",
            "answer_generation_model": os.getenv("GROQ_MODEL"),
            "evaluator_model": GEMINI_MODEL,
            "embedding_model": EMBEDDING_MODEL,
            "total_questions": len(evaluation_results),
            "average_scores": average_scores,
            "individual_results": evaluation_results
        }

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            REPORT_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        # Step 5: Display summary.
        print("\n" + "=" * 80)
        print("RAGAS EVALUATION SUMMARY")
        print("=" * 80)

        for metric_name, details in average_scores.items():

            score = details["average"]
            successful = details["successful_evaluations"]
            total = details["total_evaluations"]

            if score is not None:

                print(
                    f"{metric_name}: {score:.4f} "
                    f"({successful}/{total} successful)"
                )

            else:

                print(
                    f"{metric_name}: Not available "
                    f"(0/{total} successful)"
                )

        print("\nResponse cache:")
        print(CACHE_PATH)

        print("\nEvaluation report:")
        print(REPORT_PATH)

    finally:

        print("\nClosing Gemini client...")

        try:
            await gemini_client.aio.aclose()
        finally:
            gemini_client.close()

        print("Gemini client closed.")


# --------------------------------------------------
# ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    asyncio.run(run_evaluation())
