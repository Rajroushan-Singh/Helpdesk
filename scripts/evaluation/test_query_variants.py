
from src.helpdesk.hybrid_retriever import HybridPolicyRetriever


QUERY_GROUPS = {
    "PHISHING": [
        "What should an employee do after receiving a phishing email?",
        "What should employees do when they receive a suspicious or unexpected email?",
        "Don't open attachments or click links in unexpected emails. Report suspicious emails to IT.",
        "How should an employee report a suspected security incident, and what details should be included?",
    ],
    "PASSWORD": [
        "What are the company's password requirements?",
        "What is the recommended minimum password length and MFA requirement?",
        "Password expiration, account lockout, password reuse and password manager requirements.",
    ],
}


def main():
    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5,
        rrf_constant=60
    )

    for group, queries in QUERY_GROUPS.items():
        print("\n" + "#" * 90)
        print(f"QUERY GROUP: {group}")
        print("#" * 90)

        for query in queries:
            print(f"\nQUERY: {query}")
            results = retriever.search(query)

            for rank, chunk in enumerate(results, start=1):
                print(
                    f"{rank}. {chunk.get('document_name')} | "
                    f"{chunk.get('section')} | "
                    f"Rerank: {chunk.get('rerank_score')}"
                )


if __name__ == "__main__":
    main()
