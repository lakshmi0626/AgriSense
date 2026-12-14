from app.services import _knowledge_engine_answer


def test_tomato_fertilizer_question_returns_telugu_guidance():
    result = _knowledge_engine_answer("టమాటా పంటకు ఏ ఎరువులు సరిపోతాయి?", "te")
    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "మాగిన పశువుల ఎరువు" in result["answer"]
    assert "NPK" in result["answer"]
