from app.models import RecommendationRequest


def test_recommendation_accepts_documented_minimum_and_maximum_values():
    request = RecommendationRequest(
        nitrogen=0,
        phosphorus=300,
        potassium=0,
        ph=14,
        temperature=-10,
        humidity=100,
        rainfall=5000,
    )
    assert request.nitrogen == 0
    assert request.phosphorus == 300
    assert request.ph == 14
    assert request.temperature == -10
    assert request.rainfall == 5000
