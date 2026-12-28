
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config.settings import VECTOR_STORE_DIR, REPORTS_DIR


QUERIES = [
    "What should an employee do if their laptop is stolen?",
    "How can employees access the company VPN?",
    "What are the password requirements?",
    "What happens when an employee leaves the company?",
    "How should a security incident be reported?",
    "Which MFA methods are resistant to phishing?"
]


def load_chunks():

    chunks_file = VECTOR_STORE_DIR / "chunks.json"

    with open(chunks_file, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    return chunks


def main():

    chunks = load_chunks()

    if not chunks:
        raise ValueError("No chunks found.")

    print("Total chunks:", len(chunks))

    chunk_texts = [
        chunk["text"]
        for chunk in chunks
    ]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        max_features=10000,
        sublinear_tf=True
    )

    chunk_vectors = vectorizer.fit_transform(chunk_texts)

    results = []

    for query in QUERIES:

        query_vector = vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            chunk_vectors
        )[0]

        ranked_indices = scores.argsort()[::-1][:5]

        print("\n" + "=" * 80)
        print("QUERY:", query)
        print("=" * 80)

        for rank, index in enumerate(ranked_indices, start=1):

            chunk = chunks[index]

            result = {
                "query": query,
                "rank": rank,
                "chunk_id": chunk.get("chunk_id"),
                "document_name": chunk.get("document_name"),
                "section": chunk.get("section"),
                "score": float(scores[index]),
                "text": chunk["text"]
            }

            results.append(result)

            print(f"\nRank: {rank}")
            print("Document:", result["document_name"])
            print("Section:", result["section"])
            print(f"TF-IDF Score: {result['score']:.4f}")
            print("Content:", result["text"][:400])

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORTS_DIR / "chunk_tfidf_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nResults saved:", output_file)


if __name__ == "__main__":
    main()
