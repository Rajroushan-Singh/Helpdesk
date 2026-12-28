
import csv
import json
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

RESULTS_FILE = (
    ROOT / "data" / "processed" / "reports"
    / "generator_comparison_results.json"
)

WORKSHEET_FILE = (
    ROOT / "data" / "processed" / "reports"
    / "generator_manual_evaluation.csv"
)

SUMMARY_FILE = (
    ROOT / "data" / "processed" / "reports"
    / "generator_comparison_summary.json"
)

MARKDOWN_FILE = (
    ROOT / "data" / "processed" / "reports"
    / "generator_comparison_summary.md"
)

GENERATORS = ["Groq", "DSPy"]


def load_results():
    with open(RESULTS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["results"]


def create_review_worksheet(results):
    """Create a manual evaluation worksheet without overwriting annotations."""

    if WORKSHEET_FILE.exists():
        print("Manual evaluation worksheet already exists.")
        print("Existing annotations will be preserved.")
        return

    fields = [
        "generator",
        "case_id",
        "expected_behavior",
        "question",
        "answer",
        "retrieved_evidence",
        "claim_labels",
        "fact_labels",
        "abstention_label",
    ]

    with open(
        WORKSHEET_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for case in results:
            evidence = "\n\n".join(
                chunk.get("text", "")
                for chunk in case.get("retrieved_chunks", [])
            )

            for generator in GENERATORS:
                answer = case.get(
                    f"{generator.lower()}_answer", ""
                )

                writer.writerow({
                    "generator": generator,
                    "case_id": case["case_id"],
                    "expected_behavior": case["expected_behavior"],
                    "question": case["question"],
                    "answer": answer,
                    "retrieved_evidence": evidence,
                    "claim_labels": "",
                    "fact_labels": "",
                    "abstention_label": "",
                })

    print(f"Review worksheet created: {WORKSHEET_FILE}")


def parse_labels(value):
    if not value:
        return []

    return [
        label.strip().upper()
        for label in value.split("|")
        if label.strip()
    ]


def safe_percentage(numerator, denominator):
    if denominator == 0:
        return None

    return round(numerator / denominator * 100, 2)



def evaluate_manual_labels():
    metrics = {
        generator: {
            "supported_claims": 0,
            "unsupported_claims": 0,
            "covered_facts": 0,
            "missed_facts": 0,
            "correct_abstentions": 0,
            "incorrect_abstentions": 0,
        }
        for generator in GENERATORS
    }

    if not WORKSHEET_FILE.exists():
        return metrics

    with open(
        WORKSHEET_FILE,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            generator = (row.get("generator") or "").strip()

            if generator not in metrics:
                continue

            current = metrics[generator]

            # Support both old and new CSV column names.
            claim_value = (
                row.get("claim_labels")
                or row.get("claim_label")
                or ""
            )

            fact_value = (
                row.get("fact_labels")
                or row.get("fact_label")
                or ""
            )

            for label in parse_labels(claim_value):
                if label == "SUPPORTED":
                    current["supported_claims"] += 1
                elif label == "UNSUPPORTED":
                    current["unsupported_claims"] += 1

            for label in parse_labels(fact_value):
                if label == "COVERED":
                    current["covered_facts"] += 1
                elif label == "MISSED":
                    current["missed_facts"] += 1

            abstention = (
                row.get("abstention_label") or ""
            ).strip().upper()

            if abstention == "CORRECT":
                current["correct_abstentions"] += 1
            elif abstention == "INCORRECT":
                current["incorrect_abstentions"] += 1

    return metrics


def calculate_automatic_metrics(results):
    output = {}

    for generator in GENERATORS:
        key = f"{generator.lower()}_answer"
        latency_key = f"{generator.lower()}_latency_seconds"

        answers = [
    (case.get(key) or "").strip()
    for case in results
]

        latencies = [
            float(case[latency_key])
            for case in results
            if case.get(latency_key) is not None
        ]

        successful_latencies = [
            float(case[latency_key])
            for case in results
            if (case.get(key) or "").strip()
            and case.get(latency_key) is not None
        ]

        output[generator] = {
            "attempts": len(results),
            "successful_answers": sum(bool(a) for a in answers),
            "empty_answers": sum(not bool(a) for a in answers),
            "success_rate_percent": safe_percentage(
                sum(bool(a) for a in answers),
                len(results)
            ),
            "average_latency_all_attempts": (
                round(statistics.mean(latencies), 3)
                if latencies else None
            ),
            "average_latency_successful_answers": (
                round(statistics.mean(successful_latencies), 3)
                if successful_latencies else None
            ),
            "median_latency": (
                round(statistics.median(latencies), 3)
                if latencies else None
            ),
        }

    paired = []

    for case in results:
        groq_answer = (case.get("groq_answer") or "").strip()
        dspy_answer = (case.get("dspy_answer") or "").strip()
        groq_time = case.get("groq_latency_seconds")
        dspy_time = case.get("dspy_latency_seconds")

        if groq_answer and dspy_answer and groq_time is not None and dspy_time is not None:
            paired.append({
                "groq": float(groq_time),
                "dspy": float(dspy_time),
            })

    if paired:
        groq_average = statistics.mean(x["groq"] for x in paired)
        dspy_average = statistics.mean(x["dspy"] for x in paired)

        output["paired_latency"] = {
            "paired_cases": len(paired),
            "groq_average_seconds": round(groq_average, 3),
            "dspy_average_seconds": round(dspy_average, 3),
            "dspy_latency_change_percent": round(
                (dspy_average - groq_average) / groq_average * 100,
                2
            ) if groq_average else None,
        }
    else:
        output["paired_latency"] = {"paired_cases": 0}

    return output


def calculate_retrieval_metrics(results):
    expected = 0
    retrieved = 0
    fully_covered_cases = 0

    for case in results:
        expected_docs = case.get("expected_documents", [])

        retrieved_ids = {
            chunk.get("document_id", "").split("_")[0]
            for chunk in case.get("retrieved_chunks", [])
        }

        expected += len(expected_docs)
        retrieved += sum(
            doc in retrieved_ids for doc in expected_docs
        )

        if expected_docs and all(
            doc in retrieved_ids for doc in expected_docs
        ):
            fully_covered_cases += 1

    return {
        "expected_document_recall_at_5_percent": safe_percentage(
            retrieved, expected
        ),
        "cases_with_all_expected_documents_retrieved": fully_covered_cases,
        "total_cases": len(results),
    }


def calculate_quality_metrics(manual):
    output = {}

    for generator, values in manual.items():
        supported = values["supported_claims"]
        unsupported = values["unsupported_claims"]
        covered = values["covered_facts"]
        missed = values["missed_facts"]

        total_claims = supported + unsupported
        total_facts = covered + missed

        abstention_total = (
            values["correct_abstentions"]
            + values["incorrect_abstentions"]
        )

        output[generator] = {
            "faithfulness_percent": safe_percentage(
                supported, total_claims
            ),
            "completeness_percent": safe_percentage(
                covered, total_facts
            ),
            "unsupported_claim_rate_percent": safe_percentage(
                unsupported, total_claims
            ),
            "abstention_accuracy_percent": safe_percentage(
                values["correct_abstentions"], abstention_total
            ),
            "reviewed_claims": total_claims,
            "reviewed_facts": total_facts,
            "reviewed_abstention_cases": abstention_total,
        }

    return output


def write_markdown(summary):
    lines = [
        "# NeuraDesk Generator Comparison",
        "",
        "## Dataset",
        "",
        f"- Answer cases: {summary['total_cases']}",
        "- Generators: Groq baseline and DSPy",
        "- Both generators receive the same retrieved context per case.",
        "",
        "## Automatic Results",
        "",
        "| Metric | Groq | DSPy |",
        "|---|---:|---:|",
    ]

    auto = summary["automatic"]

    for label, key in [
        ("Successful answers", "successful_answers"),
        ("Empty answers", "empty_answers"),
        ("Success rate (%)", "success_rate_percent"),
        ("Average latency (seconds)", "average_latency_all_attempts"),
        ("Median latency (seconds)", "median_latency"),
    ]:
        lines.append(
            f"| {label} | {auto['Groq'].get(key)} "
            f"| {auto['DSPy'].get(key)} |"
        )

    lines += [
        "",
        "## Manually Evaluated Quality",
        "",
        "| Metric | Groq | DSPy |",
        "|---|---:|---:|",
    ]

    quality = summary["quality"]

    for label, key in [
        ("Faithfulness (%)", "faithfulness_percent"),
        ("Completeness (%)", "completeness_percent"),
        ("Unsupported claim rate (%)", "unsupported_claim_rate_percent"),
        ("Abstention accuracy (%)", "abstention_accuracy_percent"),
    ]:
        lines.append(
            f"| {label} | {quality['Groq'].get(key)} "
            f"| {quality['DSPy'].get(key)} |"
        )

    lines += [
        "",
        "## Retrieval Context",
        "",
        f"- Expected-document Recall@5: "
        f"{summary['retrieval']['expected_document_recall_at_5_percent']}%",
        f"- Cases retrieving all expected documents: "
        f"{summary['retrieval']['cases_with_all_expected_documents_retrieved']}"
        f"/{summary['retrieval']['total_cases']}",
        "",
        "## Paired Latency",
        "",
        f"Cases with two successful answers: "
        f"{auto['paired_latency']['paired_cases']}",
        f"DSPy latency change: "
        f"{auto['paired_latency'].get('dspy_latency_change_percent')}%",
        "",
        "Note: Positive DSPy latency change means DSPy was slower. "
        "Quality scores are calculated only from manually entered labels. "
        "Null values mean no labels were available.",
    ]

    MARKDOWN_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )


def main():
    if not RESULTS_FILE.exists():
        raise FileNotFoundError(
            f"Results file not found: {RESULTS_FILE}"
        )

    results = load_results()

    print(f"\nLoaded {len(results)} evaluation records.")

    create_review_worksheet(results)

    manual = evaluate_manual_labels()

    summary = {
        "project": "NeuraDesk",
        "evaluation_type": "Groq_vs_DSPy",
        "total_cases": len(results),
        "automatic": calculate_automatic_metrics(results),
        "quality": calculate_quality_metrics(manual),
        "retrieval": calculate_retrieval_metrics(results),
        "manual_label_counts": manual,
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    write_markdown(summary)

    print("\n===== GENERATOR IMPACT =====")

    for generator in GENERATORS:
        print(f"\n{generator}")
        print(json.dumps(summary["automatic"][generator], indent=4))
        print(json.dumps(summary["quality"][generator], indent=4))

    print("\nRetrieval metrics:")
    print(json.dumps(summary["retrieval"], indent=4))

    print("\nReports saved:")
    print(SUMMARY_FILE)
    print(MARKDOWN_FILE)
    print(WORKSHEET_FILE)


if __name__ == "__main__":
    main()
