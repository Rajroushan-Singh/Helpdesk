MIN_RERANK_SCORE = 0.0


def has_sufficient_relevance(retrieved_chunks):
    """
    Check whether the best retrieved chunk is relevant enough
    to pass to the answer-generation model.
    """

    if not retrieved_chunks:
        return False

    best_score = retrieved_chunks[0].get("rerank_score")

    if best_score is None:
        return False

    return best_score >= MIN_RERANK_SCORE