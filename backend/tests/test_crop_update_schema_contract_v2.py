import pytest
from pydantic import ValidationError
from app.schemas.domain import CropUpdate


def test_crop_update_allows_independent_field_changes():
    update = CropUpdate(notes="Checked leaves", location="Tenali")
    assert update.notes == "Checked leaves"
    assert update.location == "Tenali"
    assert update.crop_name is None


@pytest.mark.parametrize("area", [0, -2, 10001])
def test_crop_update_rejects_invalid_area(area):
    with pytest.raises(ValidationError):
        CropUpdate(land_area_acres=area)
