from app.services import _knowledge_engine_answer


def test_rice_yellowing_question_returns_actionable_english_guidance():
    result = _knowledge_engine_answer(
        "My rice leaves are turning yellow. What should I check?",
        "en",
    )

    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "nitrogen deficiency" in result["answer"]
    assert "standing stagnant water" in result["answer"]
