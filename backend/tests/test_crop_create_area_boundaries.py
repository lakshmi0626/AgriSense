import pytest
from pydantic import ValidationError
from app.schemas.domain import CropCreate

def payload(**overrides):
    data={"crop_name":"Rice","land_area_acres":1.5}; data.update(overrides); return data

@pytest.mark.parametrize("area", [0.01,1,10000])
def test_valid_acreage(area):
    assert CropCreate(**payload(land_area_acres=area)).land_area_acres == area

@pytest.mark.parametrize("area", [0,-0.5,10000.1])
def test_invalid_acreage_is_rejected(area):
    with pytest.raises(ValidationError): CropCreate(**payload(land_area_acres=area))

def test_crop_name_minimum_length_is_enforced():
    with pytest.raises(ValidationError): CropCreate(**payload(crop_name="R"))
