import pytest
from pydantic import ValidationError

from app.schemas.domain import CropUpdate


def test_crop_update_accepts_single_field_patch():
    payload = CropUpdate(land_area_acres=3.25)
    assert payload.land_area_acres == 3.25
    assert payload.crop_name is None


def test_crop_update_rejects_non_positive_area():
    with pytest.raises(ValidationError):
        CropUpdate(land_area_acres=0)
