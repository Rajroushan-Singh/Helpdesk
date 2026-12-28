from src.helpdesk.retrieval_guard import has_sufficient_relevance


def test_relevant_results_are_accepted():
    chunks = [
        {"rerank_score": 5.36},
        {"rerank_score": 3.21},
    ]

    assert has_sufficient_relevance(chunks) is True


def test_irrelevant_results_are_rejected():
    chunks = [
        {"rerank_score": -6.15},
        {"rerank_score": -10.29},
    ]

    assert has_sufficient_relevance(chunks) is False


def test_empty_results_are_rejected():
    assert has_sufficient_relevance([]) is False


def test_missing_rerank_score_is_rejected():
    chunks = [{"text": "Some policy content"}]

    assert has_sufficient_relevance(chunks) is False


def test_zero_score_is_accepted():
    chunks = [{"rerank_score": 0.0}]

    assert has_sufficient_relevance(chunks) is True