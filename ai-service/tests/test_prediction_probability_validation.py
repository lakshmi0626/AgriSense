import pytest
from pydantic import ValidationError

from app.models import ImageAnalysisResponse, PredictionCandidate


@pytest.mark.parametrize("confidence", [0.0, 0.01, 0.5, 0.99, 1.0])
def test_prediction_candidate_accepts_probability_range(confidence):
    candidate = PredictionCandidate(label="Rice leaf blight", confidence=confidence)
    assert candidate.confidence == confidence


@pytest.mark.parametrize("confidence", [-0.01, 1.01, 2.0])
def test_prediction_candidate_rejects_out_of_range_probability(confidence):
    with pytest.raises(ValidationError):
        PredictionCandidate(label="Rice leaf blight", confidence=confidence)


@pytest.mark.parametrize("confidence", [0.0, 0.42, 1.0])
def test_image_analysis_accepts_valid_probability(confidence):
    response = ImageAnalysisResponse(
        status="success",
        label="Rice leaf blight",
        confidence=confidence,
        disclaimer="AI screening is not a definitive diagnosis.",
    )
    assert response.confidence == confidence


@pytest.mark.parametrize("confidence", [-0.1, 1.1])
def test_image_analysis_rejects_invalid_probability(confidence):
    with pytest.raises(ValidationError):
        ImageAnalysisResponse(
            status="success",
            label="Rice leaf blight",
            confidence=confidence,
            disclaimer="AI screening is not a definitive diagnosis.",
        )
