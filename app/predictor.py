
from pathlib import Path
import joblib


class TicketPredictor:

    def __init__(self, model_path="models/ticket_router_model.pkl"):
        project_root = Path(__file__).resolve().parents[1]
        self.model_path = project_root / model_path

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model not found: {self.model_path}"
            )

        self.model = joblib.load(self.model_path)
        self.labels = list(self.model.classes_)

    def predict(self, text: str, k: int = 3) -> dict:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Ticket text cannot be empty.")

        probabilities = self.model.predict_proba([text])[0]
        ranked_indices = probabilities.argsort()[::-1][:k]

        top_k = [
            {
                "queue": self.labels[i],
                "score": round(float(probabilities[i]), 4)
            }
            for i in ranked_indices
        ]

        return {
            "queue": top_k[0]["queue"],
            "confidence": top_k[0]["score"],
            "top_k": top_k
        }
