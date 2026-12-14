from app.services import _knowledge_engine_answer


def test_rice_yellowing_question_returns_telugu_guidance():
    result = _knowledge_engine_answer(
        "వరి ఆకులు పసుపు రంగులోకి మారుతున్నాయి",
        "te",
    )

    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "వరి ఆకులు" in result["answer"]
    assert "నత్రజని" in result["answer"]
