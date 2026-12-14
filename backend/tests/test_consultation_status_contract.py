import pytest
from pydantic import ValidationError
from app.schemas.domain import ConsultationStatusUpdate


@pytest.mark.parametrize("status", ["pending", "accepted", "in_progress", "completed", "cancelled"])
def test_consultation_accepts_supported_lifecycle_status(status):
    assert ConsultationStatusUpdate(status=status).status == status


def test_consultation_rejects_unknown_lifecycle_status():
    with pytest.raises(ValidationError):
        ConsultationStatusUpdate(status="archived")
