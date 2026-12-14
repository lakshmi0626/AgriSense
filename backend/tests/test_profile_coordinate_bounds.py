import pytest
from pydantic import ValidationError
from app.schemas.auth import UpdateProfileRequest


def test_profile_accepts_valid_coordinates():
    profile = UpdateProfileRequest(latitude=16.3067, longitude=80.4365)
    assert profile.latitude == 16.3067
    assert profile.longitude == 80.4365


@pytest.mark.parametrize("latitude", [-90.01, 90.01])
def test_profile_rejects_latitude_outside_globe(latitude):
    with pytest.raises(ValidationError):
        UpdateProfileRequest(latitude=latitude)


@pytest.mark.parametrize("longitude", [-180.01, 180.01])
def test_profile_rejects_longitude_outside_globe(longitude):
    with pytest.raises(ValidationError):
        UpdateProfileRequest(longitude=longitude)
