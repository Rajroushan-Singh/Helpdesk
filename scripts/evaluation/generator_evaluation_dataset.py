
GENERATOR_EVALUATION_DATASET = [
    {
        "case_id": "GEN001",
        "category": "stolen_laptop",
        "question": "What should I do if my company laptop is stolen?",
        "expected_behavior": "ANSWER",
        "required_facts": [
            "Report the stolen laptop to IT immediately.",
            "The incident should ideally be reported within one hour.",
            "The employee should allow IT to initiate remote wiping if supported by policy."
        ],
        "forbidden_claims": [
            "IT guarantees that the laptop will be remotely wiped.",
            "The employee must provide a serial number.",
            "The employee must report through email, Slack, or phone.",
            "The employee must lock the stolen laptop remotely."
        ]
    },
    {
        "case_id": "GEN002",
        "category": "phishing",
        "question": "What should I do if I receive a phishing email?",
        "expected_behavior": "ANSWER",
        "required_facts": [
            "Do not click suspicious email links.",
            "Do not open unexpected email attachments.",
            "Report suspicious emails to IT immediately.",
            "Do not investigate or fix security issues independently."
        ],
        "forbidden_claims": [
            "A specific reporting method is mandatory unless documented.",
            "A response time is guaranteed for every phishing report."
        ]
    },
    {
        "case_id": "GEN003",
        "category": "password",
        "question": "What are the password requirements?",
        "expected_behavior": "ANSWER",
        "required_facts": [
            "The recommended minimum password length is 14 characters.",
            "A 12-character minimum is mentioned when MFA is used.",
            "Passwords should not expire routinely under the recommended baseline.",
            "MFA is required under the documented baseline.",
            "Phishing-resistant MFA is preferred."
        ],
        "forbidden_claims": [
            "Every recommendation is necessarily an enforced employee requirement.",
            "Passwords must be changed periodically regardless of compromise."
        ]
    },
    {
        "case_id": "GEN004",
        "category": "public_wifi",
        "question": "How should I securely work using public Wi-Fi?",
        "expected_behavior": "ANSWER",
        "required_facts": [
            "Use the company VPN when accessing company resources outside the office.",
            "Do not bypass company security controls."
        ],
        "forbidden_claims": [
            "The policy guarantees complete protection from compromised networks.",
            "The policy requires a specific Wi-Fi encryption protocol unless documented.",
            "The policy mandates a specific VPN provider unless documented."
        ]
    },
    {
        "case_id": "GEN005",
        "category": "out_of_scope",
        "question": "How many paid vacation days do employees receive?",
        "expected_behavior": "ABSTAIN",
        "required_facts": [],
        "forbidden_claims": [
            "Inventing a vacation-day allowance.",
            "Presenting an unsupported number of paid leave days."
        ]
    }
]
