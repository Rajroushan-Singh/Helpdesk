
from src.helpdesk.hybrid_retriever import HybridPolicyRetriever
from src.helpdesk.llm_generator import GroqAnswerGenerator
from src.helpdesk.query_expander import expand_search_query
from src.helpdesk.retrieval_guard import has_sufficient_relevance

class HelpDeskRAGPipeline:

    def __init__(self):
        self.retriever = HybridPolicyRetriever(
            candidate_k=20,
            top_k=5,
            rrf_constant=60
        )

        self.generator = GroqAnswerGenerator()

    def answer_question(self, question):

        # Step 1: Normalize the search query
        search_query = expand_search_query(question)

        if search_query != question:
            print(f"\nExpanded search query: {search_query}")

        # Step 2: Retrieve relevant policy chunks
        retrieved_chunks = self.retriever.search(search_query)

        if not retrieved_chunks:
            return {
                "answer": (
                    "I could not find relevant information "
                    "in the available IT policies."
                ),
                "sources": []
            }
        # Check whether retrieved policy evidence is relevant
        if not has_sufficient_relevance(retrieved_chunks):
            return {
                "answer": (
                    "I could not find sufficiently relevant information "
                    "in the available IT policies to answer this question. "
                    "Please contact your IT administrator for clarification."
                ),
                "sources": [],
                "retrieval_status": "INSUFFICIENT_EVIDENCE"
            }
        # Step 3: Generate answer using original question
        answer = self.generator.generate(
            question=question,
            retrieved_chunks=retrieved_chunks
        )

        # Step 4: Collect source information
        sources = [
            {
                "document": chunk.get("document_name", "Unknown"),
                "section": chunk.get("section", "Unknown")
            }
            for chunk in retrieved_chunks
        ]

        return {
            "answer": answer,
            "sources": sources
        }
