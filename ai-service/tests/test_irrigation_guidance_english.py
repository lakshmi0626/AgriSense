from app.services import _knowledge_engine_answer


def test_irrigation_answer_mentions_moisture_timing_and_drip():
    result = _knowledge_engine_answer("How often should I irrigate my crop?", "en")
    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "soil moisture" in result["answer"]
    assert "early morning or late evening" in result["answer"]
    assert "Drip irrigation" in result["answer"]
