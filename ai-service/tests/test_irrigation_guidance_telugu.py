from app.services import _knowledge_engine_answer


def test_irrigation_answer_returns_telugu_drip_guidance():
    result = _knowledge_engine_answer("పంటకు నీరు ఎప్పుడు పెట్టాలి?", "te")
    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "నేల తేమ" in result["answer"]
    assert "బిందు సేద్యం" in result["answer"]
