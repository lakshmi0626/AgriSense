"""AgriBot conversational AI service (OpenAI LLM + bilingual EN/TE agronomy engine)."""

import os
from typing import Any

import httpx

SUGGESTED_QUESTIONS = {
    "en": [
        "My rice leaves are turning yellow. What should I check?",
        "What fertilizer is suitable for tomato?",
        "How do I prevent pests naturally?",
        "What are the best practices for growing paddy?",
        "How often should I irrigate chilli in summer?",
    ],
    "te": [
        "నా వరి పంట ఆకులు పసుపు రంగులోకి మారుతున్నాయి.",
        "టమాటా పంటకు ఏ ఎరువులు సరిపోతాయి?",
        "పురుగులను సహజంగా ఎలా నివారించాలి?",
        "వరి సాగులో మంచి యాజమాన్య పద్ధతులు ఏవి?",
        "మిరప పంటకు నీరు ఎప్పుడు పెట్టాలి?",
    ],
}


def _knowledge_engine_answer(
    message: str,
    language: str,
    diagnosis_context: dict[str, Any] | None = None,
) -> dict[str, str]:
    q = message.lower()

    # Follow-up about a specific Crop Doctor diagnosis
    if diagnosis_context and any(
        k in q
        for k in [
            "this disease",
            "diagnosis",
            "treatment",
            "spray",
            "cure",
            "control",
            "ఈ వ్యాధి",
            "తెగులు",
            "నివారణ",
            "మందు",
        ]
    ):
        disease = diagnosis_context.get("predicted_disease", "the detected condition")
        crop = diagnosis_context.get("crop_type", "your crop")
        treatments = diagnosis_context.get("treatment_guidance") or []
        preventions = diagnosis_context.get("preventive_measures") or []
        summary_en = " ".join(treatments[:2] + preventions[:1]) or (
            "Isolate badly affected leaves and consult an AgriSense expert before applying chemicals."
        )
        en = (
            f"For {crop} ({disease}): {summary_en} "
            "Always follow the label dosage and confirm with an Agriculture Expert if symptoms spread."
        )
        te = (
            f"{crop} పంటలో గుర్తించిన సమస్య ({disease}) కోసం: ముందుగా తీవ్రంగా దెబ్బతిన్న ఆకులను తొలగించండి. "
            "పంట పొలంలో గాలి, నీటి పారుదల సరిగ్గా ఉండేలా చూడండి. రసాయన మందులు వాడే ముందు AgriSense వ్యవసాయ నిపుణుడిని సంప్రదించండి."
        )
        return {
            "answer": te if language == "te" else en,
            "source": "AgriSense Agronomy Knowledge Engine (Diagnosis Follow-up)",
            "mode": "KNOWLEDGE_ENGINE",
        }

    # Yellowing rice leaves / paddy nitrogen or zinc deficiency
    if any(k in q for k in ["yellow", "పసుపు"]) and any(k in q for k in ["rice", "paddy", "వరి"]):
        en = (
            "Yellowing in rice leaves commonly happens due to nitrogen deficiency, zinc deficiency, "
            "standing stagnant water, or early bacterial/blast stress. Check if older lower leaves are pale yellow "
            "(nitrogen) or if rusty brown flecks appear on mid-leaves (zinc). Drain stagnant water for 24-48 hours, "
            "check leaf underside for hoppers, and apply split nitrogen or zinc sulfate based on soil guidance."
        )
        te = (
            "వరి ఆకులు పసుపు రంగులోకి మారడానికి ప్రధాన కారణాలు: నత్రజని (యూరియా) లోపం, జింక్ లోపం, "
            "పొలంలో ఎక్కువ రోజులు నీరు నిలిచిపోవడం లేదా ఆకు తుప్పు/బ్యాక్టీరియా తెగులు. "
            "ముందుగా నిలిచిన నీటిని 1-2 రోజులు బయటకు పంపండి. పాత ఆకులు పాలిపోతే విడతల వారీగా నత్రజని వేయండి; "
            "ఆకులపై తుప్పు మచ్చలు ఉంటే జింక్ సల్ఫేట్ వాడకం గురించి వ్యవసాయ అధికారిని సంప్రదించండి."
        )
    elif any(k in q for k in ["tomato", "టమాటా"]) and any(k in q for k in ["fertil", "nutri", "ఎరువు", "పోషక"]):
        en = (
            "Tomato grows best with well-decomposed farmyard manure or compost before planting, followed by "
            "balanced NPK (basal phosphorus and potassium, with split nitrogen at vegetative and flowering stages). "
            "Avoid excess nitrogen during fruiting, as it increases blight risk and causes blossom-end rot if calcium is low."
        )
        te = (
            "టమాటా పంటకు నాట్లు వేసే ముందు బాగా మాగిన పశువుల ఎరువు లేదా కంపోస్ట్ వేయాలి. "
            "తర్వాత నేల పరీక్ష ఆధారంగా సమతుల్య NPK ఎరువులను విడతల వారీగా వేయండి. "
            "కాయ దశలో యూరియా ఎక్కువగా వేస్తే ఆకు మాడు తెగులు పెరుగుతుంది కాబట్టి పూత, కాయ దశల్లో పొటాష్ మరియు కాల్షియం సమతుల్యత చూసుకోండి."
        )
    elif any(k in q for k in ["paddy", "rice", "వరి"]) and any(
        k in q for k in ["practice", "grow", "cultivat", "సాగు", "పద్ధత", "ఎలా"]
    ):
        en = (
            "Best practices for paddy: (1) Use certified blast-tolerant seed and treat seeds before nursery sowing; "
            "(2) Transplant 20-25 day seedlings at proper spacing; (3) Maintain 2-5 cm shallow water rather than deep flooding; "
            "(4) Apply nitrogen in 3 split doses (basal, active tillering, panicle initiation); (5) Monitor weekly for blast and stem borer."
        )
        te = (
            "వరి సాగులో ఉత్తమ పద్ధతులు: (1) తెగుళ్లను తట్టుకునే ధృవీకరించిన విత్తనాలు ఎంచుకుని విత్తన శుద్ధి చేయండి; "
            "(2) 20-25 రోజుల నారును సరైన దూరంలో నాటండి; (3) పొలంలో ఎల్లప్పుడూ 2-5 సెం.మీ లోతు మాత్రమే నీరు ఉంచండి; "
            "(4) నత్రజని ఎరువును 3 విడతల్లో వేయండి; (5) వారానికొకసారి అగ్గి తెగులు, కాండం తొలుచు పురుగు కోసం పరిశీలించండి."
        )
    elif any(k in q for k in ["pest", "insect", "bug", "worm", "చీడ", "పురుగు"]):
        en = (
            "To prevent pests safely: (1) Keep field bunds weed-free; (2) Install yellow sticky traps for whiteflies/aphids "
            "and pheromone traps for borers; (3) Encourage natural predators like ladybird beetles; "
            "(4) Use neem oil (1500 ppm) early when pest numbers are low, and consult an Agriculture Expert before chemical sprays."
        )
        te = (
            "పురుగులను సురక్షితంగా నివారించడానికి: (1) పొలం గట్లపై కలుపు లేకుండా శుభ్రంగా ఉంచండి; "
            "(2) రసం పీల్చే పురుగుల కోసం పసుపు అట్టలు, కాయ/కాండం తొలుచు పురుగులకు లింగాకర్షక బుట్టలు పెట్టండి; "
            "(3) ప్రారంభ దశలో వేప నూనె (1500 ppm) పిచికారీ చేయండి; తీవ్రమైతే వ్యవసాయ నిపుణుడి సలహా తీసుకోండి."
        )
    elif any(k in q for k in ["water", "irrigat", "moisture", "నీరు", "నీటిపారుదల"]):
        en = (
            "Water crops based on soil moisture, weather forecast, and growth stage. Irrigate in the early morning or late evening "
            "to reduce evaporation and fungal leaf wetness. Drip irrigation is ideal for tomato, chilli, cotton, mango, and banana."
        )
        te = (
            "నేల తేమ, వాతావరణ అంచనా మరియు పంట దశను బట్టి నీరు పెట్టండి. ఆవిరి నష్టం మరియు తెగుళ్లు తగ్గించడానికి ఉదయం లేదా సాయంత్రం మాత్రమే నీరు ఇవ్వండి. "
            "టమాటా, మిరప, పత్తి, మామిడి, అరటి పంటలకు బిందు సేద్యం (డ్రిప్) చాలా మేలు చేస్తుంది."
        )
    elif any(k in q for k in ["soil", "ph", "compost", "మట్టి", "నేల"]):
        en = (
            "Test your soil every 1-2 years for pH, organic carbon, and NPK. Adding farmyard manure, vermicompost, or green manure "
            "improves water retention and nutrient uptake across red, black, and alluvial soils."
        )
        te = (
            "ప్రతి 1-2 సంవత్సరాలకు ఒకసారి నేల pH మరియు NPK పరీక్ష చేయించండి. పశువుల ఎరువు, వర్మీ కంపోస్ట్ లేదా పచ్చిరొట్ట ఎరువు వేయడం వల్ల నేల సారం మరియు నీటి నిల్వ సామర్థ్యం పెరుగుతుంది."
        )
    else:
        en = (
            "I can help with crop care, leaf diseases, fertilizers, irrigation, and pest prevention for Rice, Tomato, Cotton, "
            "Chilli, Maize, Groundnut, Mango, and Banana. Share your crop name, growth stage, and symptoms for specific guidance."
        )
        te = (
            "వరి, టమాటా, పత్తి, మిరప, మొక్కజొన్న, వేరుశెనగ, మామిడి, అరటి పంటల సంరక్షణ, తెగుళ్లు, ఎరువులు, నీటిపారుదలపై నేను సహాయం చేయగలను. "
            "ఖచ్చితమైన సలహా కోసం మీ పంట పేరు, పెరుగుదల దశ మరియు కనిపిస్తున్న లక్షణాలు చెప్పండి."
        )

    return {
        "answer": te if language == "te" else en,
        "source": "AgriSense Bilingual Agronomy Engine",
        "mode": "KNOWLEDGE_ENGINE",
    }


def answer_question(
    message: str,
    language: str,
    history: list[dict[str, str]] | None = None,
    diagnosis_context: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Answer a farmer question using OpenAI API when configured, or the bilingual agronomy engine."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")

    if api_key:
        lang_instruction = (
            "Respond in clear, simple Telugu (తెలుగు) that rural farmers can easily understand."
            if language == "te"
            else "Respond in clear, simple English that farmers can easily understand."
        )
        system_prompt = (
            "You are AgriBot, a helpful, practical AI agricultural assistant in the AgriSense app. "
            f"{lang_instruction} Keep answers concise, actionable, and safe. "
            "Do not invent hardware sensor readings. Always advise confirming chemical pesticide dosages "
            "with a local agriculture officer or verified AgriSense expert."
        )
        if diagnosis_context:
            system_prompt += (
                f"\nContext from farmer's recent Crop Doctor scan: "
                f"Crop={diagnosis_context.get('crop_type')}, "
                f"Predicted={diagnosis_context.get('predicted_disease')}, "
                f"Confidence={diagnosis_context.get('confidence')}, "
                f"Uncertain={diagnosis_context.get('is_uncertain')}."
            )

        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        for item in (history or [])[-8:]:
            role = "assistant" if item.get("sender") == "assistant" else "user"
            messages.append({"role": role, "content": item.get("content", "")})
        messages.append({"role": "user", "content": message})

        try:
            with httpx.Client(timeout=20.0) as client:
                resp = client.post(
                    f"{base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={"model": model, "messages": messages, "temperature": 0.4, "max_tokens": 450},
                )
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"].strip()
                return {
                    "answer": content,
                    "source": f"AgriBot LLM ({model})",
                    "mode": "OPENAI_LLM",
                }
        except Exception:
            # Graceful fallback to deterministic agronomy engine if external LLM fails
            pass

    return _knowledge_engine_answer(message, language, diagnosis_context)


def recommend(data: dict) -> dict:
    return {
        "status": "BASELINE_ONLY",
        "recommendations": [],
        "explanation": "Use Soil Health & Crop Doctor modules alongside local extension recommendations.",
        "inputs_received": list(data.keys()),
    }
