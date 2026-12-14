from app.services import _knowledge_engine_answer


def test_paddy_cultivation_answer_covers_seedling_water_and_scouting():
    result = _knowledge_engine_answer("What are the best practices for growing paddy?", "en")
    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "certified blast-tolerant seed" in result["answer"]
    assert "2-5 cm shallow water" in result["answer"]
    assert "stem borer" in result["answer"]
