from app.services import _knowledge_engine_answer


def test_response_contains_mode_and_non_empty_answer():
    result = _knowledge_engine_answer("How can I improve my crop yield?", "en")
    assert isinstance(result, dict)
    assert result.get("mode")
    assert isinstance(result.get("answer"), str)
    assert result["answer"].strip()
