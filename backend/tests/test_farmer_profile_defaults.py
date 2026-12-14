from app.schemas.auth import FarmerProfileOut


def test_farmer_profile_defaults_state_and_preferred_crops():
    profile = FarmerProfileOut()
    assert profile.state == "Andhra Pradesh"
    assert profile.preferred_crops == []


def test_farmer_profile_default_crop_lists_are_independent():
    first = FarmerProfileOut()
    second = FarmerProfileOut()
    first.preferred_crops.append("Rice")
    assert second.preferred_crops == []
