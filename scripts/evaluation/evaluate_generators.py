
import csv
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parents[2]
REPORT_DIR = BASE_DIR / "data" / "processed" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = REPORT_DIR / "generator_manual_evaluation.csv"
SUMMARY_FILE = REPORT_DIR / "generator_comparison_summary.csv"


def safe_percentage(numerator, denominator):
    if denominator == 0:
        return 0.0
    return round((numerator / denominator) * 100, 2)


def evaluate_generator(rows, generator_name):
    total_claims = 0
    supported_claims = 0
    unsupported_claims = 0

    total_required_facts = 0
    covered_required_facts = 0

    total_abstention_cases = 0
    correct_abstentions = 0

    latencies = []

    for row in rows:
        # Claim-level labels: SUPPORTED or UNSUPPORTED
        if row["claim_label"].strip():
            labels = [
                item.strip().upper()
                for item in row["claim_label"].split("|")
                if item.strip()
            ]

            total_claims += len(labels)
            supported_claims += labels.count("SUPPORTED")
            unsupported_claims += labels.count("UNSUPPORTED")

        # Required-fact labels: COVERED or MISSED
        if row["fact_label"].strip():
            labels = [
                item.strip().upper()
                for item in row["fact_label"].split("|")
                if item.strip()
            ]

            total_required_facts += len(labels)
            covered_required_facts += labels.count("COVERED")

        # Abstention labels: CORRECT or INCORRECT
        if row["expected_behavior"] == "ABSTAIN":
            total_abstention_cases += 1

            if row["abstention_label"].strip().upper() == "CORRECT":
                correct_abstentions += 1

        if row["latency_seconds"].strip():
            latencies.append(float(row["latency_seconds"]))

    average_latency = (
        round(sum(latencies) / len(latencies), 3)
        if latencies else 0.0
    )

    return {
        "generator": generator_name,
        "faithfulness_percent": safe_percentage(
            supported_claims, total_claims
        ),
        "completeness_percent": safe_percentage(
            covered_required_facts, total_required_facts
        ),
        "unsupported_claim_rate_percent": safe_percentage(
            unsupported_claims, total_claims
        ),
        "abstention_accuracy_percent": safe_percentage(
            correct_abstentions, total_abstention_cases
        ),
        "average_latency_seconds": average_latency,
        "total_claims_reviewed": total_claims,
        "total_facts_reviewed": total_required_facts,
        "abstention_cases_reviewed": total_abstention_cases,
    }


def main():
    if not INPUT_FILE.exists():
        print(f"Evaluation file not found: {INPUT_FILE}")
        return

    with INPUT_FILE.open("r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    if not rows:
        print("No evaluation records found.")
        return

    results = []

    for generator in ["Groq", "DSPy"]:
        generator_rows = [
            row for row in rows
            if row["generator"].strip().lower() == generator.lower()
        ]

        if generator_rows:
            results.append(
                evaluate_generator(generator_rows, generator)
            )

    if not results:
        print("No Groq or DSPy evaluation records found.")
        return

    fieldnames = list(results[0].keys())

    with SUMMARY_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print("\n===== GENERATOR EVALUATION =====")

    for result in results:
        print(f"\n{result['generator']}")
        print(f"Faithfulness: {result['faithfulness_percent']}%")
        print(f"Completeness: {result['completeness_percent']}%")
        print(
            "Unsupported claim rate: "
            f"{result['unsupported_claim_rate_percent']}%"
        )
        print(
            "Abstention accuracy: "
            f"{result['abstention_accuracy_percent']}%"
        )
        print(
            "Average latency: "
            f"{result['average_latency_seconds']} seconds"
        )

    print(f"\nCSV report saved to: {SUMMARY_FILE}")


if __name__ == "__main__":
    main()
