from pydantic import ValidationError
import pytest
from app.models import PredictionCandidate

@pytest.mark.parametrize('confidence', [0.0, 0.25, 0.999, 1.0])
def test_prediction_candidate_accepts_probability_range(confidence):
    item = PredictionCandidate(label='Rice — healthy', confidence=confidence)
    assert item.confidence == confidence

@pytest.mark.parametrize('confidence', [-0.01, 1.01, 2.0])
def test_prediction_candidate_rejects_out_of_range_confidence(confidence):
    with pytest.raises(ValidationError):
        PredictionCandidate(label='Rice — healthy', confidence=confidence)
