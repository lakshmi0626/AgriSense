from app.models import DiseaseDetectionResponse, ImageQualityMetrics, PredictionCandidate

def test_disease_response_keeps_bilingual_guidance_and_review_flag():
    result = DiseaseDetectionResponse(status='UNCERTAIN_REVIEW_RECOMMENDED', crop_type='Rice', predicted_disease='Uncertain leaf condition', predicted_disease_te='ఆకు సమస్య స్పష్టంగా లేదు', confidence=0.42, is_uncertain=True, uncertainty_reason='Photo is blurry', severity='unknown', symptoms=[], symptoms_te=[], possible_causes=[], possible_causes_te=[], preventive_measures=['Retake photo'], preventive_measures_te=['మళ్లీ ఫోటో తీయండి'], treatment_guidance=[], treatment_guidance_te=[], recommend_expert=True, model_name='test-model', top_predictions=[PredictionCandidate(label='Rice healthy', confidence=0.42)], image_quality=ImageQualityMetrics(width=320, height=240, blur_score=10, is_blurry=True, leaf_color_ratio=0.3), disclaimer='AI screening only.')
    assert result.is_uncertain and result.recommend_expert
    assert result.predicted_disease_te
    assert result.preventive_measures_te == ['మళ్లీ ఫోటో తీయండి']
