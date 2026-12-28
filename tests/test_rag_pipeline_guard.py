import src.helpdesk.rag_pipeline as rag_module


class FakeRetriever:
    def __init__(self, **kwargs):
        pass

    def search(self, question):
        return [
            {
                "document_name": "POL011_IT_Offboarding_Checklist",
                "section": "Hardware Recovery",
                "text": "Collect the employee's laptop.",
                "rerank_score": -6.15,
            }
        ]


class FakeGenerator:
    def __init__(self):
        self.called = False

    def generate(self, question, retrieved_chunks):
        self.called = True
        return "Generated answer"


def test_pipeline_abstains_on_irrelevant_evidence(monkeypatch):
    fake_generator = FakeGenerator()

    monkeypatch.setattr(
        rag_module,
        "HybridPolicyRetriever",
        FakeRetriever
    )

    monkeypatch.setattr(
        rag_module,
        "GroqAnswerGenerator",
        lambda: fake_generator
    )

    pipeline = rag_module.HelpDeskRAGPipeline()

    result = pipeline.answer_question(
        "How many paid vacation days does an employee receive?"
    )

    # The pipeline should reject irrelevant policy evidence.
    assert result["retrieval_status"] == "INSUFFICIENT_EVIDENCE"

    # No unsupported answer should be generated.
    assert "could not find" in result["answer"].lower()

    # No irrelevant sources should be returned.
    assert result["sources"] == []

    # Most importantly, Groq must not be called.
    assert fake_generator.called is False