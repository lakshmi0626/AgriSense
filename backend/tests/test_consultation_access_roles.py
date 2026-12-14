from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from app.routers.consultations import _assert_consultation_access

@pytest.fixture
def consultation():
    return SimpleNamespace(farmer_id="farmer-1", expert_id="expert-1")

@pytest.mark.parametrize("user", [SimpleNamespace(id="farmer-1", role="farmer"), SimpleNamespace(id="expert-1", role="expert"), SimpleNamespace(id="admin-1", role="admin")])
def test_owner_assigned_expert_and_admin_can_access(consultation, user):
    _assert_consultation_access(consultation, user)

def test_unrelated_farmer_is_forbidden(consultation):
    with pytest.raises(HTTPException) as error:
        _assert_consultation_access(consultation, SimpleNamespace(id="farmer-2", role="farmer"))
    assert error.value.status_code == 403

def test_unassigned_expert_can_access_open_consultation():
    _assert_consultation_access(SimpleNamespace(farmer_id="farmer-1", expert_id=None), SimpleNamespace(id="expert-2", role="expert"))
