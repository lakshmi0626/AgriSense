"""OpenCV leaf preprocessing + PyTorch pretrained plant disease classification."""

from functools import lru_cache
import os
from typing import Any

import cv2
import numpy as np
from PIL import Image
import torch
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification,
    MobileNetV2ImageProcessor,
)

from app.knowledge import DISEASE_PROFILES, map_model_label_to_profile
from app.models import DiseaseDetectionResponse, ImageQualityMetrics, PredictionCandidate

DEFAULT_MODEL_ID = os.getenv(
    "PLANT_DISEASE_MODEL_ID",
    "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification",
)


@lru_cache(maxsize=1)
def load_disease_model(model_id: str = DEFAULT_MODEL_ID):
    """Lazily load and cache the pretrained PyTorch plant disease classifier."""
    try:
        processor = AutoImageProcessor.from_pretrained(model_id)
    except ValueError:
        processor = MobileNetV2ImageProcessor.from_pretrained(model_id)
    model = AutoModelForImageClassification.from_pretrained(model_id)
    model.eval()
    return processor, model


def preprocess_leaf_image(image_bytes: bytes) -> tuple[Image.Image, ImageQualityMetrics]:
    """
    Decode, validate, enhance, and measure quality of an uploaded leaf photo using OpenCV.
    """
    np_buf = np.frombuffer(image_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(np_buf, cv2.IMREAD_COLOR)
    if bgr is None or bgr.size == 0:
        raise ValueError("Uploaded file could not be decoded as a valid image")

    height, width = bgr.shape[:2]
    if width < 64 or height < 64:
        raise ValueError("Image resolution is too small (minimum 64x64 pixels required)")

    # Blur check via variance of Laplacian
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    is_blurry = blur_score < 25.0

    # Estimate leaf/foliage color presence (green/yellow-brown plant tones in HSV)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    plant_mask = cv2.inRange(hsv, np.array([12, 25, 25]), np.array([95, 255, 255]))
    leaf_color_ratio = float(np.count_nonzero(plant_mask) / plant_mask.size)

    # Contrast normalization (CLAHE on lightness channel) for consistent lighting
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced_lab = cv2.merge((clahe.apply(l_ch), a_ch, b_ch))
    enhanced_bgr = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

    # Resize to 224x224 RGB for Vision classifier
    resized_bgr = cv2.resize(enhanced_bgr, (224, 224), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(resized_bgr, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(rgb)

    quality = ImageQualityMetrics(
        width=int(width),
        height=int(height),
        blur_score=round(blur_score, 2),
        is_blurry=is_blurry,
        leaf_color_ratio=round(leaf_color_ratio, 4),
    )
    return pil_image, quality


def detect_plant_disease(image_bytes: bytes, crop_type: str, language: str = "en") -> DiseaseDetectionResponse:
    """Run OpenCV preprocessing and pretrained PyTorch plant disease inference."""
    pil_image, quality = preprocess_leaf_image(image_bytes)
    processor, model = load_disease_model()

    inputs = processor(images=pil_image, return_tensors="pt")
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=-1)[0]

    top_k = min(3, probs.shape[0])
    top_vals, top_indices = torch.topk(probs, k=top_k)

    id2label: dict[int, str] = model.config.id2label
    top_predictions = [
        PredictionCandidate(
            label=str(id2label[int(idx)]).replace("___", " — ").replace("_", " "),
            confidence=round(float(val), 4),
        )
        for val, idx in zip(top_vals.tolist(), top_indices.tolist())
    ]

    best_raw_label = str(id2label[int(top_indices[0])])
    best_conf = round(float(top_vals[0]), 4)

    profile_key, is_uncertain, display_disease = map_model_label_to_profile(
        raw_label=best_raw_label,
        selected_crop=crop_type,
        confidence=best_conf,
    )

    uncertainty_reasons: list[str] = []
    if quality.is_blurry:
        is_uncertain = True
        uncertainty_reasons.append("Image appears blurry; please retake in clear focus.")
    if quality.leaf_color_ratio < 0.08:
        is_uncertain = True
        uncertainty_reasons.append("Limited leaf foliage detected in the frame.")
    if is_uncertain and profile_key == "uncertain_leaf":
        uncertainty_reasons.append(
            f"Confidence ({best_conf * 100:.1f}%) or crop match for {crop_type} is insufficient for a definitive diagnosis."
        )

    if is_uncertain:
        profile_key = "uncertain_leaf"

    profile: dict[str, Any] = DISEASE_PROFILES[profile_key]
    predicted_disease = (
        profile["disease_en"] if profile_key == "uncertain_leaf" else display_disease
    )

    return DiseaseDetectionResponse(
        status="UNCERTAIN_REVIEW_RECOMMENDED" if is_uncertain else "PREDICTED",
        crop_type=crop_type,
        predicted_disease=predicted_disease,
        predicted_disease_te=profile["disease_te"],
        confidence=best_conf,
        is_uncertain=is_uncertain,
        uncertainty_reason=" ".join(uncertainty_reasons) if uncertainty_reasons else None,
        severity=profile["severity"],
        symptoms=profile["symptoms_en"],
        symptoms_te=profile["symptoms_te"],
        possible_causes=profile["causes_en"],
        possible_causes_te=profile["causes_te"],
        preventive_measures=profile["prevention_en"],
        preventive_measures_te=profile["prevention_te"],
        treatment_guidance=profile["treatment_en"],
        treatment_guidance_te=profile["treatment_te"],
        recommend_expert=is_uncertain or profile["severity"] == "high",
        model_name=DEFAULT_MODEL_ID,
        top_predictions=top_predictions,
        image_quality=quality,
        disclaimer=(
            "AI screening uses a pretrained plant leaf vision model. Confirm chemical treatments with a "
            "verified Agriculture Expert or local extension officer."
            if language == "en"
            else "AI పరీక్ష శిక్షణ పొందిన పంట ఆకుల మోడల్ ద్వారా అందించబడుతుంది. రసాయన మందులు వాడే ముందు ధృవీకరించబడిన వ్యవసాయ నిపుణుడిని సంప్రదించండి."
        ),
    )
