from app.schemas.auth import ExpertProfileOut

def test_expert_profile_defaults_are_safe_and_explicit():
    profile = ExpertProfileOut(specialization='Crop pathology')
    assert profile.experience_years == 0
    assert profile.languages == ['en', 'te']
    assert profile.verified is False
    assert profile.rating == 0.0
    assert profile.consultation_count == 0

def test_expert_profile_preserves_verification_and_languages():
    profile = ExpertProfileOut(specialization='Soil science', verified=True, languages=['te'])
    assert profile.verified is True
    assert profile.languages == ['te']
