from app.services import _knowledge_engine_answer


def test_pest_question_returns_telugu_prevention_steps():
    result = _knowledge_engine_answer("పురుగులను సహజంగా ఎలా నివారించాలి?", "te")
    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "పసుపు అట్టలు" in result["answer"]
    assert "వ్యవసాయ నిపుణుడి సలహా" in result["answer"]
