import pytest
from pydantic import ValidationError
from app.schemas.auth import RegisterRequest


def test_registration_defaults_to_farmer_and_english():
    request = RegisterRequest(full_name="Lakshmi Farmer",
        email="farmer@example.com", password="StrongPass123")
    assert request.role == "farmer"
    assert request.preferred_language == "en"


def test_public_registration_rejects_admin_role():
    with pytest.raises(ValidationError):
        RegisterRequest(full_name="Admin User", email="admin@example.com",
            password="StrongPass123", role="admin")


def test_registration_rejects_short_password():
    with pytest.raises(ValidationError):
        RegisterRequest(full_name="Farmer User", email="farmer@example.com",
            password="short")
