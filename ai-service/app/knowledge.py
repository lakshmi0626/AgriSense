"""Structured bilingual (English & Telugu) plant disease and agronomy knowledge base."""

from typing import Any

SUPPORTED_CROPS = [
    "Rice",
    "Tomato",
    "Cotton",
    "Chilli",
    "Maize",
    "Groundnut",
    "Mango",
    "Banana",
]

DISEASE_PROFILES: dict[str, dict[str, Any]] = {
    "tomato_early_blight": {
        "crop": "Tomato",
        "disease_en": "Tomato Early Blight (Alternaria solani)",
        "disease_te": "టమాటా ఎర్లీ బ్లైట్ (ఆకు మచ్చ తెగులు)",
        "severity": "moderate",
        "symptoms_en": [
            "Dark brown circular spots with concentric target-like rings on older lower leaves.",
            "Yellow halo surrounding the brown lesions; leaves eventually dry and drop.",
        ],
        "symptoms_te": [
            "కింది పాత ఆకులపై వృత్తాకార వలయాలతో ముదురు గోధుమ రంగు మచ్చలు కనిపిస్తాయి.",
            "మచ్చల చుట్టూ పసుపు వలయం ఏర్పడి ఆకులు ఎండి రాలిపోతాయి.",
        ],
        "causes_en": [
            "Fungal pathogen Alternaria solani surviving in infected crop debris and soil.",
            "Warm, humid weather and water splashing from soil onto lower leaves.",
        ],
        "causes_te": [
            "నేలలో మరియు పాత పంట అవశేషాల్లో ఉండే Alternaria solani శిలీంధ్రం.",
            "వెచ్చని, తేమతో కూడిన వాతావరణం మరియు నీటి తుంపర్లు ఆకులపై పడటం.",
        ],
        "prevention_en": [
            "Apply organic mulch around plants to stop soil splash.",
            "Rotate tomato with non-solanaceous crops and remove heavily infected lower leaves.",
            "Water at the root zone in the morning rather than overhead sprinkling.",
        ],
        "prevention_te": [
            "మొక్కల చుట్టూ మల్చింగ్ వేసి మట్టి ఆకులపై పడకుండా ఆపండి.",
            "పంట మార్పిడి పాటించండి మరియు తీవ్రంగా దెబ్బతిన్న కింది ఆకులను తొలగించండి.",
            "ఉదయం వేళల్లో వేరుభాగంలో మాత్రమే నీరు పెట్టండి.",
        ],
        "treatment_en": [
            "Remove and destroy affected leaves away from the field.",
            "Consult a local agriculture officer before applying recommended protective fungicides (such as copper oxychloride or mancozeb as per label dose).",
        ],
        "treatment_te": [
            "వ్యాధి సోకిన ఆకులను పొలం బయట నాశనం చేయండి.",
            "స్థానిక వ్యవసాయ అధికారి సూచన మేరకు లేబుల్ మోతాదులో సిఫార్సు చేసిన శిలీంధ్రనాశినిని పిచికారీ చేయండి.",
        ],
    },
    "tomato_late_blight": {
        "crop": "Tomato",
        "disease_en": "Tomato Late Blight (Phytophthora infestans)",
        "disease_te": "టమాటా లేట్ బ్లైట్ (ఆకు మాడు తెగులు)",
        "severity": "high",
        "symptoms_en": [
            "Irregular water-soaked dark green to brown patches on leaves and stems.",
            "White cottony fungal growth on the underside of leaves in high humidity.",
        ],
        "symptoms_te": [
            "ఆకులు, కాండంపై నీటితో తడిసినట్లు ముదురు ఆకుపచ్చ లేదా గోధుమ రంగు మచ్చలు.",
            "అధిక తేమ ఉన్నప్పుడు ఆకుల కింది భాగంలో తెల్లని బూజు కనిపిస్తుంది.",
        ],
        "causes_en": [
            "Oomycete pathogen Phytophthora infestans spreading rapidly in cool, wet, cloudy weather.",
        ],
        "causes_te": [
            "చల్లని, వర్షపు లేదా మబ్బు వాతావరణంలో వేగంగా వ్యాపించే Phytophthora infestans శిలీంధ్రం.",
        ],
        "prevention_en": [
            "Ensure wide plant spacing for airflow and avoid waterlogging.",
            "Inspect fields daily during cloudy, rainy periods.",
        ],
        "prevention_te": [
            "గాలి ప్రసరణ కోసం మొక్కల మధ్య సరైన దూరం పాటించండి; నీరు నిలవకుండా చూడండి.",
            "వర్షాలు, మబ్బులు ఉన్నప్పుడు ప్రతిరోజూ పంటను పరిశీలించండి.",
        ],
        "treatment_en": [
            "Prune early infected foliage immediately to slow spread.",
            "Seek immediate verification from an agriculture expert for targeted oomycete fungicide guidance.",
        ],
        "treatment_te": [
            "వ్యాధి ప్రారంభ దశలో ఉన్న ఆకులను వెంటనే తొలగించండి.",
            "వెంటనే వ్యవసాయ నిపుణుడిని సంప్రదించి తగిన నివారణ మందుల మోతాదు తీసుకోండి.",
        ],
    },
    "tomato_bacterial_spot": {
        "crop": "Tomato",
        "disease_en": "Tomato Bacterial Spot",
        "disease_te": "టమాటా బాక్టీరియల్ ఆకు మచ్చ",
        "severity": "moderate",
        "symptoms_en": [
            "Small, dark, greasy or water-soaked spots on leaves that may turn brown and drop out.",
        ],
        "symptoms_te": [
            "ఆకులపై చిన్న ముదురు గోధుమ లేదా నీటి మచ్చలు ఏర్పడి రంధ్రాలుగా మారతాయి.",
        ],
        "causes_en": ["Xanthomonas bacteria spread by rain splash, wind, and contaminated tools."],
        "causes_te": ["వర్షపు నీటి తుంపర్లు మరియు కలుషితమైన పనిముట్ల ద్వారా వ్యాపించే బాక్టీరియా."],
        "prevention_en": ["Use disease-free certified seed and avoid working in wet foliage."],
        "prevention_te": ["ధృవీకరించిన విత్తనాలు వాడండి; ఆకులు తడిగా ఉన్నప్పుడు పొలంలో పనులు చేయకండి."],
        "treatment_en": ["Remove infected plants/leaves and verify copper-based bactericide options with an expert."],
        "treatment_te": ["ప్రభావిత ఆకులను తొలగించి, నిపుణుల సూచనతో కాపర్ ఆధారిత నివారణ చర్యలు తీసుకోండి."],
    },
    "maize_common_rust": {
        "crop": "Maize",
        "disease_en": "Maize Common Rust (Puccinia sorghi)",
        "disease_te": "మొక్కజొన్న తుప్పు తెగులు",
        "severity": "moderate",
        "symptoms_en": [
            "Small, elongated cinnamon-brown pustules scattered on both upper and lower leaf surfaces.",
        ],
        "symptoms_te": [
            "ఆకుల పైభాగంలో, కింది భాగంలో దాల్చినచెక్క-గోధుమ రంగు పొక్కులు కనిపిస్తాయి.",
        ],
        "causes_en": ["Wind-borne fungal spores thriving in cool to moderate temperatures with morning dew."],
        "causes_te": ["మంచు, చల్లని గాలి వాతావరణంలో గాలి ద్వారా వ్యాపించే శిలీంధ్ర బీజాలు."],
        "prevention_en": ["Plant rust-tolerant maize hybrids and avoid late sowing."],
        "prevention_te": ["తుప్పు తెగులు తట్టుకునే మొక్కజొన్న రకాలను ఎంచుకోండి; సకాలంలో విత్తండి."],
        "treatment_en": ["Monitor severity; consult local extension staff if pustules cover >15% of upper leaves."],
        "treatment_te": ["పై ఆకులలో ఎక్కువ భాగానికి వ్యాపిస్తే స్థానిక వ్యవసాయ అధికారి సలహాతో చర్యలు తీసుకోండి."],
    },
    "maize_northern_leaf_blight": {
        "crop": "Maize",
        "disease_en": "Maize Northern Corn Leaf Blight",
        "disease_te": "మొక్కజొన్న ఆకు మాడు తెగులు",
        "severity": "moderate",
        "symptoms_en": [
            "Long, cigar-shaped greyish-green to tan lesions running parallel to leaf veins.",
        ],
        "symptoms_te": [
            "ఆకు ఈనెలకు సమాంతరంగా పొడవైన బూడిద-ఆకుపచ్చ లేదా గోధుమ రంగు మచ్చలు.",
        ],
        "causes_en": ["Fungus Exserohilum turcicum favored by heavy dew and moderate temperatures."],
        "causes_te": ["అధిక మంచు మరియు తేమ వాతావరణంలో పెరిగే శిలీంధ్రం."],
        "prevention_en": ["Rotate maize with legumes/pulses and incorporate residue after harvest."],
        "prevention_te": ["పంట కోత తర్వాత అవశేషాలను తొలగించి పప్పుధాన్యాలతో పంట మార్పిడి చేయండి."],
        "treatment_en": ["Consult an agriculture officer before spraying registered fungicides during silking."],
        "treatment_te": ["పూత/కంకి దశలో నిపుణుల సూచనతో మాత్రమే సిఫార్సు చేసిన మందులు వాడండి."],
    },
    "rice_leaf_blast": {
        "crop": "Rice",
        "disease_en": "Rice Leaf Blast (Magnaporthe oryzae)",
        "disease_te": "వరి అగ్గి తెగులు (లీఫ్ బ్లాస్ట్)",
        "severity": "high",
        "symptoms_en": [
            "Spindle- or diamond-shaped spots with grey/white centers and dark brown margins.",
            "Severe infection causes leaves to dry and fields to appear burnt.",
        ],
        "symptoms_te": [
            "ఆకులపై బూడిద లేదా తెలుపు మధ్యభాగం, ముదురు గోధుమ అంచులతో డైమండ్ ఆకారపు మచ్చలు.",
            "తెగులు తీవ్రమైతే ఆకులు కాలిపోయినట్లు ఎండిపోతాయి.",
        ],
        "causes_en": [
            "Excess nitrogen fertilizer, high humidity, prolonged leaf wetness, and susceptible varieties.",
        ],
        "causes_te": [
            "అధిక నత్రజని ఎరువులు, రాత్రిపూట అధిక తేమ మరియు పొగమంచు.",
        ],
        "prevention_en": [
            "Apply nitrogen in split doses instead of heavy single applications.",
            "Maintain proper plant spacing and drain excess standing water temporarily if needed.",
        ],
        "prevention_te": [
            "నత్రజని (యూరియా) ఎరువును ఒకేసారి కాకుండా విడతల వారీగా వేయండి.",
            "మొక్కల మధ్య సరైన దూరం పాటించండి మరియు అదనపు నీటిని బయటకు పంపండి.",
        ],
        "treatment_en": [
            "Stop excess urea application immediately.",
            "Verify tricyclazole or recommended blast management with a local agriculture officer.",
        ],
        "treatment_te": [
            "యూరియా వేయడం వెంటనే ఆపండి.",
            "స్థానిక వ్యవసాయ అధికారి సూచనతో సిఫార్సు చేసిన బ్లాస్ట్ నివారణ చర్యలు తీసుకోండి.",
        ],
    },
    "healthy_leaf": {
        "crop": "General",
        "disease_en": "Healthy Leaf — No Visible Disease Detected",
        "disease_te": "ఆరోగ్యకరమైన ఆకు — స్పష్టమైన తెగులు లక్షణాలు లేవు",
        "severity": "low",
        "symptoms_en": ["Leaf tissue appears uniformly green with no obvious necrotic spots or mold."],
        "symptoms_te": ["ఆకు ఆరోగ్యకరమైన ఆకుపచ్చ రంగులో ఉంది; స్పష్టమైన మచ్చలు లేదా బూజు లేదు."],
        "causes_en": ["Normal healthy crop growth."],
        "causes_te": ["సాధారణ ఆరోగ్యకరమైన పంట పెరుగుదల."],
        "prevention_en": [
            "Continue regular field scouting, balanced nutrition, and proper irrigation scheduling.",
        ],
        "prevention_te": [
            "క్రమం తప్పకుండా పంట పరిశీలన, సమతుల్య ఎరువులు మరియు సరైన నీటిపారుదల కొనసాగించండి.",
        ],
        "treatment_en": ["No chemical treatment needed. Keep monitoring weekly."],
        "treatment_te": ["ఎలాంటి పురుగుమందులు అవసరం లేదు. వారానికొకసారి పంటను గమనించండి."],
    },
    "uncertain_leaf": {
        "crop": "General",
        "disease_en": "Uncertain / Requires Expert Verification",
        "disease_te": "అనిశ్చిత ఫలితం — వ్యవసాయ నిపుణుల పరిశీలన అవసరం",
        "severity": "unknown",
        "symptoms_en": [
            "Visual features did not match a high-confidence class for the selected crop.",
        ],
        "symptoms_te": [
            "ఎంచుకున్న పంటకు సంబంధించిన స్పష్టమైన వ్యాధి లక్షణాలు అధిక నమ్మకంతో గుర్తించబడలేదు.",
        ],
        "causes_en": [
            "Image lighting, blur, background clutter, or a crop-specific disease outside the pretrained model classes.",
        ],
        "causes_te": [
            "ఫోటో స్పష్టత లోపం, వెలుతురు తక్కువగా ఉండటం లేదా మోడల్ శిక్షణలో లేని ప్రత్యేక వ్యాధి కావచ్చు.",
        ],
        "prevention_en": [
            "Retake a close-up photo of a single affected leaf in bright natural daylight against a plain background.",
        ],
        "prevention_te": [
            "పగటి వెలుతురులో ప్రభావితమైన ఒక ఆకును దగ్గరగా, స్పష్టంగా ఫోటో తీసి మళ్లీ ప్రయత్నించండి.",
        ],
        "treatment_en": [
            "Do not spray pesticides based on an uncertain reading. Contact a verified AgriSense Agriculture Expert.",
        ],
        "treatment_te": [
            "నిర్ధారణ కాని ఫలితం ఆధారంగా మందులు పిచికారీ చేయకండి. ధృవీకరించబడిన వ్యవసాయ నిపుణుడిని సంప్రదించండి.",
        ],
    },
}


def map_model_label_to_profile(raw_label: str, selected_crop: str, confidence: float) -> tuple[str, bool, str]:
    """
    Map a PlantVillage / Vision classifier label + user-selected crop + confidence
    to an honest profile key, is_uncertain flag, and human-readable disease label.
    """
    norm = raw_label.lower()
    crop_norm = selected_crop.strip().lower()

    is_healthy = "healthy" in norm
    # Crops directly represented in PlantVillage 38-class MobileNetV2: Tomato, Corn_(maize)
    label_crop_match = (
        (crop_norm == "tomato" and "tomato" in norm)
        or (crop_norm == "maize" and ("corn" in norm or "maize" in norm))
    )

    if is_healthy and confidence >= 0.65 and (label_crop_match or confidence >= 0.80):
        return "healthy_leaf", False, f"{selected_crop} — Healthy Leaf"

    if "tomato" in norm and "early_blight" in norm and crop_norm == "tomato" and confidence >= 0.55:
        return "tomato_early_blight", False, "Tomato Early Blight"
    if "tomato" in norm and "late_blight" in norm and crop_norm == "tomato" and confidence >= 0.55:
        return "tomato_late_blight", False, "Tomato Late Blight"
    if "tomato" in norm and "bacterial_spot" in norm and crop_norm == "tomato" and confidence >= 0.55:
        return "tomato_bacterial_spot", False, "Tomato Bacterial Spot"

    if ("corn" in norm or "maize" in norm) and "common_rust" in norm and crop_norm == "maize" and confidence >= 0.55:
        return "maize_common_rust", False, "Maize Common Rust"
    if ("corn" in norm or "maize" in norm) and "northern_leaf_blight" in norm and crop_norm == "maize" and confidence >= 0.55:
        return "maize_northern_leaf_blight", False, "Maize Northern Leaf Blight"

    # Format raw model label cleanly while being honest about uncertainty if low confidence or cross-crop
    pretty_raw = raw_label.replace("___", " — ").replace("_", " ").strip()
    if confidence < 0.60 or not label_crop_match:
        return "uncertain_leaf", True, f"Uncertain ({pretty_raw})"

    return "uncertain_leaf", True, pretty_raw
