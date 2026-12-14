from pydantic import ValidationError
import pytest

from app.schemas.domain import UserStatusUpdateIn

def test_user_status_requires_explicit_boolean():
    assert UserStatusUpdateIn(is_active=False).is_active is False
    assert UserStatusUpdateIn(is_active=True).is_active is True

@pytest.mark.parametrize('value', ['false', 'true', 1, None])
def test_user_status_rejects_non_boolean_values(value):
    with pytest.raises(ValidationError):
        UserStatusUpdateIn.model_validate({'is_active': value}, strict=True)
