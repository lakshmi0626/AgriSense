from typing import Any, Literal
from pydantic import BaseModel, Field


class ChatHistoryItem(BaseModel):
    sender: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)
    language: Literal["en", "te"] = "en"
    history: list[ChatHistoryItem] = Field(default_factory=list)
    diagnosis_context: dict[str, Any] | None = None


class RecommendationRequest(BaseModel):
    nitrogen: float = Field(ge=0, le=300)
    phosphorus: float = Field(ge=0, le=300)
    potassium: float = Field(ge=0, le=300)
    ph: float = Field(ge=0, le=14)
    temperature: float = Field(ge=-10, le=60)
    humidity: float = Field(ge=0, le=100)
    rainfall: float = Field(ge=0, le=5000)


class PredictionCandidate(BaseModel):
    label: str
    confidence: float = Field(ge=0, le=1)


class ImageQualityMetrics(BaseModel):
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    blur_score: float = Field(ge=0)
    is_blurry: bool
    leaf_color_ratio: float = Field(ge=0, le=1)


class DiseaseDetectionResponse(BaseModel):
    status: str
    crop_type: str
    predicted_disease: str
    predicted_disease_te: str
    confidence: float = Field(ge=0, le=1)
    is_uncertain: bool
    uncertainty_reason: str | None = None
    severity: str
    symptoms: list[str]
    symptoms_te: list[str]
    possible_causes: list[str]
    possible_causes_te: list[str]
    preventive_measures: list[str]
    preventive_measures_te: list[str]
    treatment_guidance: list[str]
    treatment_guidance_te: list[str]
    recommend_expert: bool
    model_name: str
    top_predictions: list[PredictionCandidate]
    image_quality: ImageQualityMetrics
    disclaimer: str


class ImageAnalysisResponse(BaseModel):
    status: str
    label: str | None
    confidence: float | None = Field(default=None, ge=0, le=1)
    disclaimer: str
