
from pathlib import Path
import joblib


class TicketClassifier:

    def __init__(self, model_path):

        model_path = Path(model_path)

        if not model_path.exists():
            raise FileNotFoundError(
                f"Classifier model not found: {model_path}"
            )

        # Load the saved scikit-learn model
        self.model = joblib.load(model_path)

        print("Ticket classifier loaded successfully.")
        print("Model type:", type(self.model).__name__)

    def predict(self, subject, description):

        ticket_text = f"{subject} {description}"

        prediction = self.model.predict([ticket_text])[0]

        return {
            "category": str(prediction)
        }
