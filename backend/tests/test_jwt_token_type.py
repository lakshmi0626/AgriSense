import uuid
from datetime import timedelta

import pytest
from fastapi import HTTPException

from app.core.security import create_token, decode_token


def test_decode_token_rejects_refresh_token_when_access_expected():
    token = create_token(
        subject=str(uuid.uuid4()),
        role="farmer",
        token_type="refresh",
        expires_delta=timedelta(minutes=5),
    )
    with pytest.raises(HTTPException) as exc:
        decode_token(token, expected_type="access")
    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid token type"


def test_decode_token_accepts_matching_token_type():
    token = create_token(
        subject=str(uuid.uuid4()),
        role="farmer",
        token_type="access",
        expires_delta=timedelta(minutes=5),
    )
    assert decode_token(token, expected_type="access")["type"] == "access"
