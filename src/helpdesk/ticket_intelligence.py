
from pathlib import Path

from src.helpdesk.ticket_classifier import TicketClassifier
from src.helpdesk.ticket_extractor import TicketExtractor
from src.helpdesk.priority_engine import TicketPriorityEngine


class TicketIntelligenceEngine:

    def __init__(self, model_path=None):

        project_root = Path(__file__).resolve().parents[2]

        if model_path is None:
            model_path = (
                project_root / "neuradesk_ticket_classifier.pkl"
            )

        # Initialize all three components
        self.classifier = TicketClassifier(model_path)
        self.extractor = TicketExtractor()
        self.priority_engine = TicketPriorityEngine()

        print("Ticket Intelligence Engine initialized.")

    def process_ticket(self, subject, description):

        print("\nProcessing incoming ticket...")

        # Step 1: Predict ticket category using ML
        classification = self.classifier.predict(
            subject=subject,
            description=description
        )

        # Step 2: Extract structured information using LLM
        extracted_info = self.extractor.extract(
            subject=subject,
            description=description
        )

        # Step 3: Assign priority using deterministic rules
        priority = self.priority_engine.assess(extracted_info)

        # Step 4: Combine all results
        result = {
            "ticket": {
                "subject": subject,
                "description": description
            },
            "classification": classification,
            "extracted_information": extracted_info,
            "priority": priority
        }

        return result
