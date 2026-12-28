from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.query_expander import expand_search_query


QUESTIONS = [
    "What are the company's password requirements?",
    "What should an employee do after receiving a phishing email?",
]


def main():
    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5,
        rrf_constant=60
    )

    for question in QUESTIONS:
        search_query = expand_search_query(question)

        print("\n" + "=" * 80)
        print("ORIGINAL QUESTION:", question)
        print("EXPANDED QUERY:", search_query)
        print("=" * 80)

        results = retriever.search(search_query)

        for index, result in enumerate(results, start=1):
            print(f"\nRank: {index}")
            print("Document:", result.get("document_name"))
            print("Section:", result.get("section"))
            print("Rerank Score:", result.get("rerank_score"))


if __name__ == "__main__":
    main()