
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config.settings import POLICY_DATA_DIR, REPORTS_DIR


def load_original_documents():

    documents = []

    for file_path in POLICY_DATA_DIR.glob("*.md"):

        text = file_path.read_text(encoding="utf-8")

        if not text.strip():
            continue

        documents.append({
            "document_name": file_path.stem,
            "text": text
        })

    return documents


def main():

    documents = load_original_documents()

    if not documents:
        raise ValueError("No original policy documents found.")

    print("Original documents:", len(documents))

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        max_features=10000,
        sublinear_tf=True
    )

    document_texts = [
        document["text"]
        for document in documents
    ]

    document_vectors = vectorizer.fit_transform(document_texts)

    queries = [
        "What should an employee do if their laptop is stolen?",
        "How can employees access the company VPN?",
        "What are the password requirements?",
        "What happens when an employee leaves the company?",
        "How should a security incident be reported?",
        "Which MFA methods are resistant to phishing?"
    ]

    results = []

    for query in queries:

        query_vector = vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            document_vectors
        )[0]

        ranked_indices = scores.argsort()[::-1][:5]

        print("\n" + "=" * 80)
        print("QUERY:", query)
        print("=" * 80)

        for rank, index in enumerate(ranked_indices, start=1):

            result = {
                "query": query,
                "rank": rank,
                "document_name": documents[index]["document_name"],
                "score": float(scores[index])
            }

            results.append(result)

            print(
                f"\nRank: {rank}"
                f"\nDocument: {result['document_name']}"
                f"\nTF-IDF Score: {result['score']:.4f}"
            )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORTS_DIR / "baseline_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\nBaseline results saved:", output_file)


if __name__ == "__main__":
    main()
