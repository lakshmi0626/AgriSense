from pydantic import ValidationError
import pytest

from app.schemas.domain import FarmingTipUpdate

def test_partial_update_keeps_only_supplied_fields():
    update = FarmingTipUpdate.model_validate({'title_te': 'కొత్త శీర్షిక', 'is_published': False})
    assert update.model_dump(exclude_unset=True) == {'title_te': 'కొత్త శీర్షిక', 'is_published': False}

def test_empty_update_is_valid_noop_payload():
    assert FarmingTipUpdate().model_dump(exclude_unset=True) == {}

def test_supplied_title_still_obeys_minimum_length():
    with pytest.raises(ValidationError):
        FarmingTipUpdate(title_en='No')
