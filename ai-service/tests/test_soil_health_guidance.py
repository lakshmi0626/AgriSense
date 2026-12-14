from app.services import _knowledge_engine_answer


def test_soil_health_question_returns_english_testing_guidance():
    result = _knowledge_engine_answer("How can I improve my soil health?", "en")
    assert "Test your soil every 1-2 years" in result["answer"]
    assert "organic carbon" in result["answer"]
    assert result["mode"] == "KNOWLEDGE_ENGINE"


def test_soil_health_question_returns_telugu_guidance():
    result = _knowledge_engine_answer("నేల ఆరోగ్యాన్ని ఎలా మెరుగుపరచాలి?", "te")
    assert "నేల pH" in result["answer"]
    assert "వర్మీ కంపోస్ట్" in result["answer"]
