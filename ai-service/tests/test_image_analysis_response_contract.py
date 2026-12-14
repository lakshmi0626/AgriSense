from app.models import ImageAnalysisResponse

def test_image_analysis_response_supports_uncertain_result_without_label():
    result = ImageAnalysisResponse(status='UNCERTAIN_REVIEW_RECOMMENDED', label=None, confidence=None, disclaimer='Please consult an expert.')
    assert result.label is None
    assert result.confidence is None
    assert 'expert' in result.disclaimer

def test_image_analysis_response_preserves_prediction():
    result = ImageAnalysisResponse(status='PREDICTED', label='Tomato healthy', confidence=0.91, disclaimer='AI screening only.')
    assert result.label == 'Tomato healthy'
