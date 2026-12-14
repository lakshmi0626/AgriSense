from app.services import SUGGESTED_QUESTIONS

def test_both_supported_languages_have_nonempty_suggestions():
    assert SUGGESTED_QUESTIONS['en']
    assert SUGGESTED_QUESTIONS['te']
    assert len(SUGGESTED_QUESTIONS['en']) == len(SUGGESTED_QUESTIONS['te'])

def test_telugu_suggestions_contain_telugu_script():
    assert any(any('\u0c00' <= char <= '\u0c7f' for char in prompt) for prompt in SUGGESTED_QUESTIONS['te'])
