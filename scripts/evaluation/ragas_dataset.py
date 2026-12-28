EVALUATION_DATASET = [
    {
        "question": "What should an employee do if their laptop is stolen?",
        "reference_answer": (
            "The employee should report the stolen laptop to IT immediately, within 1 hour "
            "if possible. Fast reporting allows IT to remotely wipe the device and secure "
            "company data. The employee should not try to investigate or fix the security "
            "issue on their own."
        ),
    },
    {
        "question": "What are the VPN requirements for remote employees?",
        "reference_answer": (
            "Remote employees must always use the company VPN when accessing company "
            "resources from outside the office, including email, cloud storage, client "
            "files and internal systems. This applies even on a home network and at client "
            "offices. Company resources must never be accessed on public Wi-Fi without the "
            "VPN. If the VPN is not working on public Wi-Fi, the employee should use their "
            "phone's mobile hotspot instead."
        ),
    },
    {
        "question": "What are the company password requirements?",
        "reference_answer": (
            "The recommended password baseline is a minimum of 14 characters, with 12 as "
            "the absolute minimum when MFA is enabled. Platform default complexity rules "
            "should be followed without adding extra ones. Passwords should never expire "
            "and should be changed only on evidence of compromise. MFA is required for all "
            "users and applications. A banned password list should be enabled, accounts "
            "should lock for 15 to 30 minutes after 5 to 10 failed attempts, and reuse of "
            "at least the last 10 passwords should be blocked. Password managers and "
            "passphrases are encouraged."
        ),
    },
    {
        "question": "What should an employee do after receiving a phishing email?",
        "reference_answer": (
            "The employee should not open attachments or click links in the email, and "
            "should report it to IT immediately without trying to investigate it on their "
            "own. The report should include what happened, when it happened, what systems "
            "or data are affected, whether any link was clicked, credentials were entered "
            "or attachments were opened, and screenshots if possible."
        ),
    },
    {
        "question": "What is the company's policy on paid vacation?",
        "reference_answer": (
            "The provided IT policy documents do not contain any information about paid "
            "vacation."
        ),
    },
]