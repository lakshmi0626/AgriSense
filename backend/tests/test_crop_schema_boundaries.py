import pytest
from pydantic import ValidationError

from app.schemas.domain import CropCreate


def test_crop_create_rejects_area_above_schema_limit():
    with pytest.raises(ValidationError):
        CropCreate(crop_name="Rice", land_area_acres=10001)


def test_crop_create_rejects_one_character_crop_name():
    with pytest.raises(ValidationError):
        CropCreate(crop_name="R", land_area_acres=1)


def test_crop_create_accepts_valid_positive_area():
    payload = CropCreate(crop_name="Rice", land_area_acres=2.5)
    assert payload.land_area_acres == 2.5
