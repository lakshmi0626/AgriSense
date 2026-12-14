import pytest
from pydantic import ValidationError

from app.models import RecommendationRequest


def valid_payload(**overrides):
    data = dict(nitrogen=80, phosphorus=40, potassium=40, ph=6.5,
                temperature=28, humidity=65, rainfall=700)
    data.update(overrides)
    return RecommendationRequest(**data)


def test_recommendation_accepts_valid_soil_and_weather_values():
    payload = valid_payload()
    assert payload.ph == 6.5
    assert payload.humidity == 65


@pytest.mark.parametrize("field,value", [
    ("nitrogen", -1), ("phosphorus", 301), ("potassium", -0.1),
    ("ph", 14.1), ("temperature", 60.1), ("humidity", 101),
    ("rainfall", 5001),
])
def test_recommendation_rejects_values_outside_documented_ranges(field, value):
    with pytest.raises(ValidationError):
        valid_payload(**{field: value})
