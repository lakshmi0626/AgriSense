from pydantic import ValidationError
import pytest

from app.schemas.domain import ConsultationStatusUpdate

@pytest.mark.parametrize('status', ['pending', 'accepted', 'in_progress', 'completed', 'cancelled'])
def test_supported_consultation_statuses_are_accepted(status):
    payload = ConsultationStatusUpdate.model_validate({'status': status})
    assert payload.status == status

@pytest.mark.parametrize('status', ['approved', 'rejected', 'closed', 'PENDING', ''])
def test_unknown_consultation_statuses_are_rejected(status):
    with pytest.raises(ValidationError):
        ConsultationStatusUpdate.model_validate({'status': status})

def test_call_type_is_optional_but_restricted_when_supplied():
    assert ConsultationStatusUpdate(status='accepted').call_type is None
    assert ConsultationStatusUpdate(status='accepted', call_type='voice').call_type == 'voice'
    with pytest.raises(ValidationError):
        ConsultationStatusUpdate(status='accepted', call_type='screen-share')
