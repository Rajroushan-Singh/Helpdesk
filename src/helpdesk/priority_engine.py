
class TicketPriorityEngine:

    def assess(self, ticket_info):

        # Combine extracted information for rule matching
        issue = ticket_info.get("issue_summary", "")
        system = ticket_info.get("affected_system", "")
        action = ticket_info.get("requested_action", "")
        impact = ticket_info.get("business_impact", "")
        urgency = ticket_info.get("urgency_indicators", [])

        text = " ".join([
            str(issue),
            str(system),
            str(action),
            str(impact),
            " ".join(str(item) for item in urgency)
        ]).lower()

        # P1: Critical security incident or widespread outage
        critical_keywords = [
            "company-wide outage",
            "organization-wide outage",
            "all employees affected",
            "entire network down",
            "ransomware",
            "active malware",
            "account compromised",
            "credentials stolen",
            "data breach"
        ]

        if any(keyword in text for keyword in critical_keywords):
            return {
                "priority": "P1",
                "level": "Critical",
                "reason": "Critical security incident or widespread outage detected."
            }

        # P2: Significant security concern or explicit urgency
        high_keywords = [
            "urgent",
            "critical",
            "immediately",
            "security incident",
            "suspicious activity",
            "device stolen",
            "laptop stolen",
            "unauthorized access",
            "multiple employees"
        ]

        if any(keyword in text for keyword in high_keywords):
            return {
                "priority": "P2",
                "level": "High",
                "reason": "High urgency or security concern detected."
            }

        # P3: Individual issue disrupting work
        work_impact_keywords = [
            "cannot access",
            "unable to access",
            "unable to work",
            "work is blocked",
            "hindering work",
            "preventing work",
            "work disruption",
            "cannot complete"
        ]

        if any(keyword in text for keyword in work_impact_keywords):
            return {
                "priority": "P3",
                "level": "Medium",
                "reason": "Individual issue is affecting normal work."
            }

        # P4: Routine requests or minor issues
        return {
            "priority": "P4",
            "level": "Low",
            "reason": "No significant urgency or business impact detected."
        }
