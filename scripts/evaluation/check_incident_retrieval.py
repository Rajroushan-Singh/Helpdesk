from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.query_expander import expand_search_query


question = (
    "What details should I include when reporting "
    "a suspected security incident?"
)

search_query = expand_search_query(question)

retriever = HybridPolicyRetriever(
    candidate_k=20,
    top_k=5,
    rrf_constant=60
)

print("\nOriginal question:", question)
print("Expanded query:", search_query)

results = retriever.search(search_query)

for rank, result in enumerate(results, start=1):
    print(f"\nRank: {rank}")
    print("Document:", result.get("document_name"))
    print("Section:", result.get("section"))
    print("Rerank score:", result.get("rerank_score"))