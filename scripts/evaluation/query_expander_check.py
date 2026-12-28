def expand_search_query(question: str) -> str:
    """
    Convert employee questions into policy-oriented
    search queries using deterministic keyword matching.
    """

    query = question.lower()

    # 1. Detailed security incident reporting
    detailed_reporting_keywords = [
        "what details",
        "what information",
        "how should i report",
        "how do i report",
        "clicked a link",
        "entered credentials",
        "opened an attachment",
        "reported a phishing",
        "suspected security incident",
    ]

    if any(keyword in query for keyword in detailed_reporting_keywords):
        return (
            "How should an employee report a suspected security incident, "
            "and what details should be included?"
        )

    # 2. Basic phishing and suspicious email questions
    phishing_keywords = [
        "phishing",
        "suspicious email",
        "unexpected email",
        "malicious email",
    ]

    if any(keyword in query for keyword in phishing_keywords):
        return (
            "What should employees do when they receive "
            "a suspicious or unexpected email?"
        )

    # 3. Password policy questions
    password_keywords = [
        "password",
        "passphrase",
        "password requirements",
    ]

    if any(keyword in query for keyword in password_keywords):
        return (
            "Password expiration, account lockout, "
            "password reuse and password manager requirements."
        )

    # 4. Keep unrelated questions unchanged
    return question