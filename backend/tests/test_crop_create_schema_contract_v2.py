import pytest
from pydantic import ValidationError
from app.schemas.domain import CropCreate


def test_crop_create_accepts_complete_optional_metadata():
    crop = CropCreate(crop_name="Tomato", land_area_acres=1.5,
        variety="Arka Rakshak", soil_type="Red soil", location="Tenali",
        notes="Drip irrigation")
    assert crop.crop_name == "Tomato"
    assert crop.land_area_acres == 1.5
    assert crop.variety == "Arka Rakshak"


@pytest.mark.parametrize("area", [0, -0.1, 10000.1])
def test_crop_create_rejects_invalid_land_area(area):
    with pytest.raises(ValidationError):
        CropCreate(crop_name="Rice", land_area_acres=area)
