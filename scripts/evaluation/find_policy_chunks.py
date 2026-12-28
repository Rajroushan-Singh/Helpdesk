
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHUNKS_PATH = PROJECT_ROOT / "data" / "processed" / "vector_store" / "chunks.json"

SEARCH_TERMS = [
    "phishing email",
    "suspicious email",
    "report to IT",
    "do not click",
    "don't click",
    "attachments",
    "credentials",
    "report immediately",
    "what to do",
]


def collect_chunks(data):
    """Collect dictionaries containing chunk text."""
    found = []

    if isinstance(data, list):
        for item in data:
            found.extend(collect_chunks(item))

    elif isinstance(data, dict):
        if isinstance(data.get("text"), str):
            found.append(data)
        else:
            for value in data.values():
                if isinstance(value, (list, dict)):
                    found.extend(collect_chunks(value))

    return found


def main():
    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    chunks = collect_chunks(data)
    print(f"Total chunks inspected: {len(chunks)}")

    matches = []

    for chunk in chunks:
        content = chunk.get("text", "")
        searchable = content.lower()

        matched_terms = [
            term for term in SEARCH_TERMS
            if term in searchable
        ]

        if matched_terms:
            matches.append((len(matched_terms), matched_terms, chunk))

    matches.sort(key=lambda item: item[0], reverse=True)

    print(f"\nMatching chunks: {len(matches)}")

    for score, terms, chunk in matches[:20]:
        print("\n" + "=" * 80)
        print(f"Document: {chunk.get('document_name', 'Unknown')}")
        print(f"Section: {chunk.get('section', 'Unknown')}")
        print(f"Matched terms: {', '.join(terms)}")
        print(f"Text:\n{chunk.get('text', '')}")


if __name__ == "__main__":
    main()
