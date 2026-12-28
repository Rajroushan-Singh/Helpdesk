
from src.helpdesk.dspy_generator import DSPyAnswerGenerator
from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.query_expander import expand_search_query
from src.helpdesk.retrieval_guard import has_sufficient_relevance


def main():

    question = "What should I do if my company laptop is stolen?"

    print("\nQuestion:", question)

    # Retrieve the same policy evidence used by NeuraDesk.
    retriever = HybridPolicyRetriever(
        candidate_k=20,
        top_k=5,
        rrf_constant=60,
    )

    search_query = expand_search_query(question)

    print("\nExpanded query:", search_query)

    retrieved_chunks = retriever.search(search_query)

    print("\nRetrieved chunks:", len(retrieved_chunks))

    if not retrieved_chunks:
        print("No policy evidence retrieved.")
        return

    if not has_sufficient_relevance(retrieved_chunks):
        print("Retrieval guard rejected the evidence.")
        return

    print("\nRetrieved sources:")

    for chunk in retrieved_chunks:
        print(
            "-",
            chunk.get("document_name", "Unknown"),
            "|",
            chunk.get("section", "Unknown"),
        )

    # Run DSPy answer generation.
    generator = DSPyAnswerGenerator()

    answer = generator.generate(
        question=question,
        retrieved_chunks=retrieved_chunks,
    )

    print("\n" + "=" * 60)
    print("DSPy GENERATED ANSWER")
    print("=" * 60)
    print(answer)


if __name__ == "__main__":
    main()
