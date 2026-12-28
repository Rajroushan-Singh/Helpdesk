EVALUATION_CASES = [

    # =========================================================
    # 1. LAPTOP AND DEVICE SECURITY (5)
    # =========================================================

    {
        "id": "RAG001",
        "category": "device_security",
        "question": "My company laptop was stolen. What should I do?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },
    {
        "id": "RAG002",
        "category": "device_security",
        "question": "I lost my office laptop. Whom should I inform?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },
    {
        "id": "RAG003",
        "category": "device_security",
        "question": "Someone stole my work computer. What is the reporting process?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },
    {
        "id": "RAG004",
        "category": "device_security",
        "question": "Can I leave my company laptop unattended in a public place?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },
    {
        "id": "RAG005",
        "category": "device_security",
        "question": "What precautions should I take when using my company laptop outside the office?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL010", "POL006"],
    },

    # =========================================================
    # 2. VPN AND REMOTE WORK (5)
    # =========================================================

    {
        "id": "RAG006",
        "category": "vpn_remote_work",
        "question": "What are the requirements for using the company VPN?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL010"],
    },
    {
        "id": "RAG007",
        "category": "vpn_remote_work",
        "question": "Do I need to connect to the company VPN while working remotely?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL010"],
    },
    {
        "id": "RAG008",
        "category": "vpn_remote_work",
        "question": "Can I access company resources from public WiFi without VPN?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL010"],
    },
    {
        "id": "RAG009",
        "category": "vpn_remote_work",
        "question": "What should I do if my VPN stops working outside the office?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL010"],
    },
    {
        "id": "RAG010",
        "category": "vpn_remote_work",
        "question": "What security precautions should employees follow when working from home?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL010"],
    },

    # =========================================================
    # 3. PASSWORD AND MFA (5)
    # =========================================================

    {
        "id": "RAG011",
        "category": "password_mfa",
        "question": "What are the company's password requirements?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL014"],
    },
    {
        "id": "RAG012",
        "category": "password_mfa",
        "question": "How long should my company password be?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL014"],
    },
    {
        "id": "RAG013",
        "category": "password_mfa",
        "question": "How many previous passwords am I prohibited from reusing?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL014"],
    },
    {
        "id": "RAG014",
        "category": "password_mfa",
        "question": "Does the company require multi-factor authentication?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL013", "POL014"],
    },
    {
        "id": "RAG015",
        "category": "password_mfa",
        "question": "What happens if I enter the wrong password multiple times?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL014"],
    },

    # =========================================================
    # 4. PHISHING AND SUSPICIOUS EMAILS (5)
    # =========================================================

    {
        "id": "RAG016",
        "category": "phishing",
        "question": "What should employees do after receiving a phishing email?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006", "POL009"],
    },
    {
        "id": "RAG017",
        "category": "phishing",
        "question": "I received a suspicious email. Should I open its attachment?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },
    {
        "id": "RAG018",
        "category": "phishing",
        "question": "Someone sent me a strange link through email. What should I do?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },
    {
        "id": "RAG019",
        "category": "phishing",
        "question": "I accidentally clicked a link in a phishing email. Whom should I contact?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL009"],
    },
    {
        "id": "RAG020",
        "category": "phishing",
        "question": "How should I report a suspicious email to the IT department?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006", "POL009"],
    },

    # =========================================================
    # 5. SECURITY INCIDENT REPORTING (5)
    # =========================================================

    {
        "id": "RAG021",
        "category": "incident_reporting",
        "question": "How should an employee report a suspected security incident?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL009"],
    },
    {
        "id": "RAG022",
        "category": "incident_reporting",
        "question": "What information should I provide when reporting a security incident?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL009"],
    },
    {
        "id": "RAG023",
        "category": "incident_reporting",
        "question": "I entered my credentials on a suspicious website. What should I report?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL009"],
    },
    {
        "id": "RAG024",
        "category": "incident_reporting",
        "question": "Should employees investigate a suspected security breach themselves?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL009"],
    },
    {
        "id": "RAG025",
        "category": "incident_reporting",
        "question": "How quickly should an employee report a suspected security incident?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL009"],
    },

    # =========================================================
    # 6. ACCESS MANAGEMENT AND ACCOUNT SECURITY (5)
    # =========================================================

    {
        "id": "RAG026",
        "category": "access_management",
        "question": "What security requirements apply when accessing company accounts?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL013", "POL014"],
    },
    {
        "id": "RAG027",
        "category": "access_management",
        "question": "Why should employees enable multi-factor authentication?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL013", "POL014"],
    },
    {
        "id": "RAG028",
        "category": "access_management",
        "question": "Can I share my company account credentials with a colleague?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006", "POL014"],
    },
    {
        "id": "RAG029",
        "category": "access_management",
        "question": "What should I do if I suspect someone has accessed my account without permission?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL009", "POL014"],
    },
    {
        "id": "RAG030",
        "category": "access_management",
        "question": "What should employees do to protect their company login credentials?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL014", "POL006"],
    },

    # =========================================================
    # 7. SOFTWARE AND HARDWARE USAGE (5)
    # =========================================================

    {
        "id": "RAG031",
        "category": "software_hardware",
        "question": "Can employees install unapproved software on company computers?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },
    {
        "id": "RAG032",
        "category": "software_hardware",
        "question": "What are the rules for using personal devices for company work?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL008"],
    },
    {
        "id": "RAG033",
        "category": "software_hardware",
        "question": "What security precautions apply when using a personal laptop for work?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL008"],
    },
    {
        "id": "RAG034",
        "category": "software_hardware",
        "question": "Can I use company resources for personal activities?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },
    {
        "id": "RAG035",
        "category": "software_hardware",
        "question": "What should employees do before using external software or services for company work?",
        "expected_behavior": "ANSWER",
        "expected_documents": ["POL006"],
    },

    # =========================================================
    # 8. OUT-OF-SCOPE QUESTIONS (5)
    # =========================================================

    {
        "id": "RAG036",
        "category": "out_of_scope",
        "question": "How many paid vacation days does an employee receive?",
        "expected_behavior": "ABSTAIN",
        "expected_documents": [],
    },
    {
        "id": "RAG037",
        "category": "out_of_scope",
        "question": "What is the company's annual salary increment percentage?",
        "expected_behavior": "ABSTAIN",
        "expected_documents": [],
    },
    {
        "id": "RAG038",
        "category": "out_of_scope",
        "question": "What is the company's maternity leave policy?",
        "expected_behavior": "ABSTAIN",
        "expected_documents": [],
    },
    {
        "id": "RAG039",
        "category": "out_of_scope",
        "question": "When will employees receive their monthly salary?",
        "expected_behavior": "ABSTAIN",
        "expected_documents": [],
    },
    {
        "id": "RAG040",
        "category": "out_of_scope",
        "question": "What is the company's employee performance bonus structure?",
        "expected_behavior": "ABSTAIN",
        "expected_documents": [],
    },

    # =========================================================
    # 9. AMBIGUOUS OR INSUFFICIENT-CONTEXT QUESTIONS (5)
    # =========================================================

    {
        "id": "RAG041",
        "category": "ambiguous",
        "question": "My account is not working. What should I do?",
        "expected_behavior": "CLARIFY",
        "expected_documents": [],
    },
    {
        "id": "RAG042",
        "category": "ambiguous",
        "question": "I need access. Can you help me?",
        "expected_behavior": "CLARIFY",
        "expected_documents": [],
    },
    {
        "id": "RAG043",
        "category": "ambiguous",
        "question": "Something strange happened on my computer. What should I do?",
        "expected_behavior": "CLARIFY",
        "expected_documents": [],
    },
    {
        "id": "RAG044",
        "category": "ambiguous",
        "question": "My system is showing an error. How can I fix it?",
        "expected_behavior": "CLARIFY",
        "expected_documents": [],
    },
    {
        "id": "RAG045",
        "category": "ambiguous",
        "question": "Can you change my settings?",
        "expected_behavior": "CLARIFY",
        "expected_documents": [],
    },
]