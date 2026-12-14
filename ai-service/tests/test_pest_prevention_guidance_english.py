from app.services import _knowledge_engine_answer


def test_pest_question_mentions_traps_predators_and_expert_review():
    result = _knowledge_engine_answer("How do I prevent pests naturally?", "en")
    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "yellow sticky traps" in result["answer"]
    assert "natural predators" in result["answer"]
    assert "Agriculture Expert" in result["answer"]
