from datetime import date
import pytest
from pydantic import ValidationError
from app.schemas.domain import CropCreate


def test_crop_create_parses_iso_sowing_date():
    crop = CropCreate(crop_name="Rice", land_area_acres=1.5, sowing_date="2026-06-15")
    assert crop.sowing_date == date(2026, 6, 15)


def test_crop_create_rejects_invalid_sowing_date():
    with pytest.raises(ValidationError):
        CropCreate(crop_name="Rice", land_area_acres=1.5, sowing_date="not-a-date")
