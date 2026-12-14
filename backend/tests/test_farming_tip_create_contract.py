from pydantic import ValidationError
import pytest

from app.schemas.domain import FarmingTipCreate

BASE = {'title_en': 'Rice water management', 'title_te': 'వరి నీటి యాజమాన్యం', 'content_en': 'Maintain shallow water and monitor field drainage.', 'content_te': 'పొలంలో తక్కువ నీరు ఉంచి మురుగు నీటిని గమనించండి.'}

def test_bilingual_farming_tip_accepts_complete_content():
    tip = FarmingTipCreate.model_validate(BASE)
    assert tip.is_published is True
    assert tip.season == 'All Seasons'
    assert tip.category == 'General'

def test_both_languages_are_required():
    with pytest.raises(ValidationError):
        FarmingTipCreate.model_validate({k: v for k, v in BASE.items() if k != 'content_te'})

def test_short_titles_and_content_are_rejected():
    with pytest.raises(ValidationError):
        FarmingTipCreate.model_validate({**BASE, 'title_en': 'Hi'})
    with pytest.raises(ValidationError):
        FarmingTipCreate.model_validate({**BASE, 'content_te': 'చిన్నది'})
