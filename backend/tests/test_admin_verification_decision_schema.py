import pytest
from pydantic import ValidationError
from app.schemas.domain import VerificationDecisionIn


@pytest.mark.parametrize("decision", ["approved", "rejected"])
def test_verification_decision_accepts_supported_states(decision):
    assert VerificationDecisionIn(decision=decision).decision == decision


def test_verification_decision_rejects_unknown_state():
    with pytest.raises(ValidationError):
        VerificationDecisionIn(decision="pending")


def test_verification_notes_respect_maximum_length():
    with pytest.raises(ValidationError):
        VerificationDecisionIn(decision="rejected", notes="x" * 1001)
