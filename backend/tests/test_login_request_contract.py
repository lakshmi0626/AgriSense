import pytest
from pydantic import ValidationError
from app.schemas.auth import LoginRequest


def test_login_accepts_email_identifier():
    request = LoginRequest(identifier="farmer@example.com", password="secret")
    assert request.identifier == "farmer@example.com"


@pytest.mark.parametrize("identifier", ["", "ab", "x" * 181])
def test_login_rejects_identifier_outside_length_bounds(identifier):
    with pytest.raises(ValidationError):
        LoginRequest(identifier=identifier, password="secret")


def test_login_rejects_empty_password():
    with pytest.raises(ValidationError):
        LoginRequest(identifier="farmer@example.com", password="")
