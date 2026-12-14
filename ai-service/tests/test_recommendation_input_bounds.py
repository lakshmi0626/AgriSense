import pytest
from pydantic import ValidationError
from app.models import RecommendationRequest
BASE={"nitrogen":90,"phosphorus":40,"potassium":40,"ph":6.5,"temperature":28,"humidity":70,"rainfall":100}

@pytest.mark.parametrize("field,value", [("nitrogen",0),("phosphorus",300),("potassium",300),("ph",14),("temperature",-10),("humidity",100),("rainfall",5000)])
def test_documented_numeric_boundaries_are_accepted(field,value):
    assert getattr(RecommendationRequest(**(BASE|{field:value})),field)==value

@pytest.mark.parametrize("field,value", [("nitrogen",-1),("phosphorus",301),("potassium",301),("ph",14.1),("temperature",60.1),("humidity",101),("rainfall",-1)])
def test_values_outside_numeric_bounds_are_rejected(field,value):
    with pytest.raises(ValidationError): RecommendationRequest(**(BASE|{field:value}))
