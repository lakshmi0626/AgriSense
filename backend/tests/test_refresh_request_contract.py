import pytest
from pydantic import ValidationError
from app.schemas.auth import RefreshRequest


def test_refresh_request_accepts_nontrivial_token():
    request = RefreshRequest(refresh_token="refresh-token-value")
    assert request.refresh_token == "refresh-token-value"


def test_refresh_request_rejects_short_token():
    with pytest.raises(ValidationError):
        RefreshRequest(refresh_token="short")
