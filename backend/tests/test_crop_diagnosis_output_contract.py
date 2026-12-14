from datetime import datetime, timezone
import uuid

from app.schemas.domain import CropDiagnosisOut

def test_diagnosis_output_keeps_uncertainty_and_guidance_fields():
    item = CropDiagnosisOut(id=uuid.uuid4(), farmer_id=uuid.uuid4(), image_id=uuid.uuid4(), crop_type='Rice', predicted_disease='Uncertain', confidence=0.31, is_uncertain=True, severity='unknown', symptoms=[], possible_causes=[], preventive_measures=['Retake a clear photo'], treatment_guidance=[], model_name='test-model', raw_predictions=[], created_at=datetime.now(timezone.utc))
    assert item.is_uncertain is True
    assert item.confidence == 0.31
    assert item.preventive_measures == ['Retake a clear photo']
    assert item.image_url == ''
