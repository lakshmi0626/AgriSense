from app.services import _knowledge_engine_answer


def test_paddy_cultivation_answer_returns_telugu_steps():
    result = _knowledge_engine_answer("వరి సాగులో మంచి యాజమాన్య పద్ధతులు ఏవి?", "te")
    assert result["mode"] == "KNOWLEDGE_ENGINE"
    assert "ధృవీకరించిన విత్తనాలు" in result["answer"]
    assert "2-5 సెం.మీ" in result["answer"]
    assert "నత్రజని ఎరువును 3 విడతల్లో" in result["answer"]
