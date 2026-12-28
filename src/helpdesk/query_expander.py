def expand_search_query(question: str) -> str:
    query = question.lower()

    # 1. Detailed security incident reporting
    detailed_reporting_keywords = [
    "what details",
    "what information",
    "how should i report",
    "how do i report",
    "clicked a link",
    "entered credentials",
    "entered my credentials",
    "credentials on a suspicious website",
    "accidentally clicked",
    "clicked a suspicious link",
    "opened an attachment",
    "suspected security incident",
    "security breach",
    "investigate a suspected",
]

    if any(keyword in query for keyword in detailed_reporting_keywords):
        return (
            "How should an employee report a suspected security incident, "
            "and what details should be included?"
        )

    # 2. Password policy
    password_keywords = [
        "password",
        "passphrase",
    ]

    if any(keyword in query for keyword in password_keywords):
        return (
            "Password expiration, account lockout, "
            "password reuse and password manager requirements."
        )

    # 3. Laptop theft or loss
    laptop_keywords = [
        "laptop",
        "work computer",
        "office computer",
        "stolen device",
        "lost device",
    ]

    if any(keyword in query for keyword in laptop_keywords):
        return (
            "What should an employee do if their company laptop is stolen?"
        )

    # 4. VPN and remote access
    vpn_keywords = [
        "vpn",
        "virtual private network",
        "public wifi",
        "public wi-fi",
        "remote access",
        "working remotely",
    ]

    if any(keyword in query for keyword in vpn_keywords):
        return (
            "What are the requirements for using the company VPN?"
        )

    # 5. Basic phishing and suspicious email
    phishing_keywords = [
        "phishing",
        "suspicious email",
        "unexpected email",
        "malicious email",
        "strange link",
        "suspicious website",
        "email attachment",
    ]

    if any(keyword in query for keyword in phishing_keywords):
        return (
            "What should employees do when they receive "
            "a suspicious or unexpected email?"
        )

    return question