EVALUATION_CASES = [
    # 1. Laptop theft
    {
        "category": "Laptop Theft",
        "question": "My company laptop was stolen. What should I do?",
        "expected_document": "POL006_Acceptable_Use_Policy",
    },
    {
        "category": "Laptop Theft",
        "question": "I lost my office laptop. Whom should I inform?",
        "expected_document": "POL006_Acceptable_Use_Policy",
    },
    {
        "category": "Laptop Theft",
        "question": "Someone stole my work computer. What is the reporting process?",
        "expected_document": "POL006_Acceptable_Use_Policy",
    },

    # 2. VPN
    {
        "category": "VPN",
        "question": "Do I need to connect to the company VPN while working remotely?",
        "expected_document": "POL010_Remote_Work_Security_Policy",
    },
    {
        "category": "VPN",
        "question": "Can I access company resources from public WiFi without VPN?",
        "expected_document": "POL010_Remote_Work_Security_Policy",
    },
    {
        "category": "VPN",
        "question": "What should I do if my VPN stops working outside the office?",
        "expected_document": "POL010_Remote_Work_Security_Policy",
    },

    # 3. Password policy
    {
        "category": "Password",
        "question": "How long should my company password be?",
        "expected_document": "POL014_Password_Policy_Best_Practice_Tracker",
    },
    {
        "category": "Password",
        "question": "Does the company require MFA and password changes?",
        "expected_document": "POL014_Password_Policy_Best_Practice_Tracker",
    },
    {
        "category": "Password",
        "question": "How many previous passwords am I prohibited from reusing?",
        "expected_document": "POL014_Password_Policy_Best_Practice_Tracker",
    },

    # 4. Phishing
    {
        "category": "Phishing",
        "question": "I received a suspicious email. Should I open its attachment?",
        "expected_document": "POL006_Acceptable_Use_Policy",
    },
    {
        "category": "Phishing",
        "question": "Someone sent me a strange link through email. What should I do?",
        "expected_document": "POL006_Acceptable_Use_Policy",
    },
    {
        "category": "Phishing",
        "question": "I accidentally clicked a link in a phishing email. Whom should I contact?",
        "expected_document": "POL009_Incident_Response_Plan",
    },

    # 5. Incident reporting
    {
        "category": "Incident Reporting",
        "question": "What information should I provide when reporting a security incident?",
        "expected_document": "POL009_Incident_Response_Plan",
    },
    {
        "category": "Incident Reporting",
        "question": "I entered my credentials on a suspicious website. What should I report?",
        "expected_document": "POL009_Incident_Response_Plan",
    },
    {
        "category": "Incident Reporting",
        "question": "Should employees investigate a suspected security breach themselves?",
        "expected_document": "POL009_Incident_Response_Plan",
    },
]