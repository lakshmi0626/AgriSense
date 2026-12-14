from app.schemas.auth import FarmerProfileOut

def test_farmer_profile_uses_andhra_pradesh_default():
    profile = FarmerProfileOut()
    assert profile.state == 'Andhra Pradesh'
    assert profile.preferred_crops == []
    assert profile.latitude is None
    assert profile.longitude is None

def test_farmer_profile_keeps_location_and_crop_preferences():
    profile = FarmerProfileOut(village='Tenali', district='Guntur', preferred_crops=['Rice', 'Chilli'], latitude=16.24, longitude=80.64)
    assert profile.village == 'Tenali'
    assert profile.preferred_crops == ['Rice', 'Chilli']
