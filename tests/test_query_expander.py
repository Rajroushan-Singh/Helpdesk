from src.helpdesk.query_expander import expand_search_query


def test_phishing_query_expansion():
    question = "What should an employee do after receiving a phishing email?"

    result = expand_search_query(question)

    assert result == (
        "What should employees do when they receive "
        "a suspicious or unexpected email?"
    )


def test_password_query_expansion():
    question = "What are the company's password requirements?"

    result = expand_search_query(question)

    assert result == (
        "Password expiration, account lockout, "
        "password reuse and password manager requirements."
    )


def test_vpn_query_expansion():
    question = "My VPN is not connecting."

    expected = "What are the requirements for using the company VPN?"

    assert expand_search_query(question) == expected


def test_laptop_theft_query_expansion():
    question = "What should I do if my laptop is stolen?"

    expected = (
        "What should an employee do if their company laptop is stolen?"
    )

    assert expand_search_query(question) == expected

def test_detailed_incident_reporting_expansion():
    question = (
        "What details should I include when reporting "
        "a suspected security incident?"
    )

    assert expand_search_query(question) == (
        "How should an employee report a suspected security incident, "
        "and what details should be included?"
    )


def test_basic_phishing_question_uses_email_policy_query():
    question = "What should an employee do after receiving a phishing email?"

    assert expand_search_query(question) == (
        "What should employees do when they receive "
        "a suspicious or unexpected email?"
    )



def test_laptop_theft_variations():
    from src.helpdesk.query_expander import expand_search_query

    queries = [
        "I lost my office laptop. Whom should I inform?",
        "Someone stole my work computer. What is the reporting process?",
    ]

    expected = (
        "What should an employee do if their company laptop is stolen?"
    )

    for query in queries:
        assert expand_search_query(query) == expected


def test_vpn_variations():
    from src.helpdesk.query_expander import expand_search_query

    queries = [
        "Do I need to connect to the company VPN while working remotely?",
        "Can I access company resources from public WiFi without VPN?",
    ]

    expected = "What are the requirements for using the company VPN?"

    for query in queries:
        assert expand_search_query(query) == expected


def test_strange_email_link():
    from src.helpdesk.query_expander import expand_search_query

    query = "Someone sent me a strange link through email. What should I do?"

    expected = (
        "What should employees do when they receive "
        "a suspicious or unexpected email?"
    )

    assert expand_search_query(query) == expected