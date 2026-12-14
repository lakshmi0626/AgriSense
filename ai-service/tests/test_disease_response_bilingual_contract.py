from app.models import DiseaseDetectionResponse, ImageQualityMetrics, PredictionCandidate

def test_uncertain_diagnosis_keeps_bilingual_guidance_and_expert_signal():
    response=DiseaseDetectionResponse(status="UNCERTAIN_REVIEW_RECOMMENDED",crop_type="Rice",predicted_disease="Uncertain leaf condition",predicted_disease_te="ఆకు సమస్య నిర్ధారణ కాలేదు",confidence=0.42,is_uncertain=True,uncertainty_reason="Image is blurry",severity="unknown",symptoms=["Visible spots"],symptoms_te=["ఆకులపై మచ్చలు"],possible_causes=["Possible fungal infection"],possible_causes_te=["శిలీంధ్ర సంక్రమణ ఉండవచ్చు"],preventive_measures=["Monitor the field"],preventive_measures_te=["పంటను పరిశీలించండి"],treatment_guidance=["Consult an expert"],treatment_guidance_te=["నిపుణుడిని సంప్రదించండి"],recommend_expert=True,model_name="test-model",top_predictions=[PredictionCandidate(label="Rice leaf",confidence=0.42)],image_quality=ImageQualityMetrics(width=224,height=224,blur_score=2,is_blurry=True,leaf_color_ratio=0.04),disclaimer="AI screening is not a definitive diagnosis.")
    assert response.is_uncertain and response.recommend_expert
    assert response.symptoms and response.symptoms_te
    assert response.treatment_guidance and response.treatment_guidance_te
