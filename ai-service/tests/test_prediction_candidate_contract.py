from app.models import PredictionCandidate


def test_prediction_candidate_keeps_label_and_confidence():
    candidate = PredictionCandidate(label="Tomato — Early blight", confidence=0.875)
    assert candidate.model_dump() == {
        "label": "Tomato — Early blight",
        "confidence": 0.875,
    }
