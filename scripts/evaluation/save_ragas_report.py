
import os
import json
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from config.settings import EMBEDDING_MODEL


PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = PROJECT_ROOT / "data" / "processed" / "reports"

CACHE_PATH = REPORT_DIR / "ragas_response_cache.json"

REPORT_PATH = REPORT_DIR / "ragas_evaluation.json"

load_dotenv(PROJECT_ROOT / ".env")

GROQ_MODEL = os.getenv("GROQ_MODEL")


# Scores from the completed evaluation in the terminal.
# None means that the metric failed and was not evaluated.

SCORES = [
    {
        "faithfulness": 0.9000,
        "answer_relevancy": 0.8574,
        "context_precision": 1.0000,
        "context_recall": 0.6667
    },
    {
        "faithfulness": 0.4444,
        "answer_relevancy": 0.0000,
        "context_precision": 0.9167,
        "context_recall": 0.7500
    },
    {
        "faithfulness": None,
        "answer_relevancy": 0.7653,
        "context_precision": 0.3250,
        "context_recall": 1.0000
    },
    {
        "faithfulness": 0.0000,
        "answer_relevancy": 0.7069,
        "context_precision": 0.0000,
        "context_recall": 0.0000
    },
    {
        "faithfulness": 0.6667,
        "answer_relevancy": 0.7697,
        "context_precision": 0.4778,
        "context_recall": 0.0000
    }
]


def main():

    if not CACHE_PATH.exists():
        raise FileNotFoundError(
            f"Response cache not found: {CACHE_PATH}"
        )

    with open(CACHE_PATH, "r", encoding="utf-8") as file:
        records = json.load(file)

    if len(records) != len(SCORES):
        raise ValueError(
            f"Expected {len(SCORES)} cached responses, "
            f"but found {len(records)}."
        )

    individual_results = []

    metric_names = [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]

    for record, score_data in zip(records, SCORES):

        scores = {}

        for metric in metric_names:

            score = score_data[metric]

            scores[metric] = {
                "score": score,
                "reason": None
            }

            if score is None:
                scores[metric]["error"] = (
                    "Groq returned invalid JSON during evaluation."
                    if metric == "faithfulness"
                    else "Evaluation failed."
                )

        individual_results.append({
            "question": record["question"],
            "reference_answer": record["reference"],
            "generated_answer": record["answer"],
            "retrieved_contexts": record["contexts"],
            "scores": scores
        })

    average_scores = {}

    for metric in metric_names:

        valid_scores = [
            result["scores"][metric]["score"]
            for result in individual_results
            if result["scores"][metric]["score"] is not None
        ]

        average_scores[metric] = {
            "average": (
                sum(valid_scores) / len(valid_scores)
                if valid_scores else None
            ),
            "successful_evaluations": len(valid_scores),
            "total_evaluations": len(individual_results)
        }

    report = {
        "project": "NeuraDesk",
        "evaluation_date": datetime.now(timezone.utc).isoformat(),
        "ragas_version": "0.4.4",
        "generation_model": GROQ_MODEL,
        "evaluation_model": GROQ_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "total_questions": len(individual_results),
        "average_scores": average_scores,
        "individual_results": individual_results
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\nEvaluation report saved successfully.")

    print("\nAVERAGE SCORES")

    for metric, data in average_scores.items():
        print(
            f"{metric}: {data['average']:.4f} "
            f"({data['successful_evaluations']}/"
            f"{data['total_evaluations']})"
            if data["average"] is not None
            else f"{metric}: Not available"
        )

    print("\nReport:", REPORT_PATH)


if __name__ == "__main__":
    main()
