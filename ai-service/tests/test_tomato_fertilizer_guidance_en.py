from app.services import _knowledge_engine_answer


def test_tomato_fertilizer_question_returns_balanced_npk_guidance():
    result = _knowledge_engine_answer("What fertilizer is suitable for tomato?", "en")
    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "balanced NPK" in result["answer"]
    assert "Avoid excess nitrogen" in result["answer"]
