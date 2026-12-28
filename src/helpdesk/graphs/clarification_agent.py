
SECURITY_INDICATORS = [
    "hacked",
    "hacking",
    "phishing",
    "ransomware",
    "malware",
    "data breach",
    "data leak",
    "unauthorized access",
    "account compromised",
    "suspicious activity",
    "security incident",
    "stolen laptop",
]


CLARIFICATION_RULES = [
    {
        "keywords": ["account is not working", "account not working"],
        "question": (
            "Which account or application is not working? "
            "Please also describe what happens when you try to use it."
        ),
    },
    {
        "keywords": ["need access", "i need access"],
        "question": (
            "Which system, application, or resource do you need access to?"
        ),
    },
    {
        "keywords": [
            "something strange happened",
            "something strange on my computer",
        ],
        "question": (
            "What happened on your computer? "
            "Please describe any unusual behavior or error messages."
        ),
    },
    {
        "keywords": [
            "system is showing an error",
            "system showing an error",
            "showing an error",
        ],
        "question": (
            "Which system is showing the error? "
            "Please share the exact error message."
        ),
    },
    {
        "keywords": [
            "change my settings",
            "change settings",
            "modify my settings",
        ],
        "question": (
            "Which settings would you like to change, "
            "and what should their new values be?"
        ),
    },
]


def run_clarification_agent(state):
    subject = state.get("subject") or ""
    description = state.get("description") or ""

    ticket_text = f"{subject} {description}".lower()

    # Security-related reports must not be treated as ordinary
    # clarification requests.
    if any(
        indicator in ticket_text
        for indicator in SECURITY_INDICATORS
    ):
        return {"clarification_result": None}

    for rule in CLARIFICATION_RULES:
        if any(
            keyword in ticket_text
            for keyword in rule["keywords"]
        ):
            return {
                "clarification_result": {
                    "required": True,
                    "status": "WAITING_FOR_INFORMATION",
                    "question": rule["question"],
                }
            }

    return {"clarification_result": None}
