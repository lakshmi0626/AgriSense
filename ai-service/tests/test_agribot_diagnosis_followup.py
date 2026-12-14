from app.services import _knowledge_engine_answer


def test_diagnosis_followup_uses_crop_and_treatment_context():
    result = _knowledge_engine_answer(
        "How should I treat this disease?",
        "en",
        {
            "crop_type": "Tomato",
            "predicted_disease": "Early blight",
            "treatment_guidance": ["Remove heavily affected leaves."],
            "preventive_measures": ["Improve airflow around plants."],
        },
    )

    assert "Tomato" in result["answer"]
    assert "Early blight" in result["answer"]
    assert "Remove heavily affected leaves" in result["answer"]
    assert result["mode"] == "KNOWLEDGE_ENGINE"
