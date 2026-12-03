from datetime import date, datetime
from typing import Any, Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field


# --- Crops (My Crops) ---
class CropCreate(BaseModel):
    crop_name: str = Field(min_length=2, max_length=80)
    variety: str | None = Field(default=None, max_length=120)
    sowing_date: date | None = None
    land_area_acres: float = Field(gt=0, le=10000)
    soil_type: str | None = Field(default=None, max_length=80)
    location: str | None = Field(default=None, max_length=180)
    notes: str | None = Field(default=None, max_length=2000)


class CropUpdate(BaseModel):
    crop_name: str | None = Field(default=None, min_length=2, max_length=80)
    variety: str | None = Field(default=None, max_length=120)
    sowing_date: date | None = None
    land_area_acres: float | None = Field(default=None, gt=0, le=10000)
    soil_type: str | None = Field(default=None, max_length=80)
    location: str | None = Field(default=None, max_length=180)
    notes: str | None = Field(default=None, max_length=2000)
    status: str | None = Field(default=None, max_length=30)


class CropOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    farmer_id: uuid.UUID
    crop_name: str
    variety: str | None = None
    sowing_date: date | None = None
    land_area_acres: float
    soil_type: str | None = None
    location: str | None = None
    notes: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime
    diagnosis_count: int = 0


# --- Crop Diagnoses ---
class CropDiagnosisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    farmer_id: uuid.UUID
    crop_id: uuid.UUID | None = None
    image_id: uuid.UUID
    image_url: str = ""
    crop_type: str
    predicted_disease: str
    confidence: float
    is_uncertain: bool
    severity: str
    symptoms: list[str]
    possible_causes: list[str]
    preventive_measures: list[str]
    treatment_guidance: list[str]
    model_name: str
    raw_predictions: list[dict[str, Any]]
    notes: str | None = None
    created_at: datetime


# --- AgriBot ---
class AgriBotChatIn(BaseModel):
    message: str = Field(min_length=2, max_length=2000)
    language: Literal["en", "te"] = "en"
    conversation_id: uuid.UUID | None = None
    crop_diagnosis_id: uuid.UUID | None = None
    voice_used: bool = False


class AIMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    conversation_id: uuid.UUID
    sender: Literal["user", "assistant"]
    content: str
    language: str
    voice_used: bool
    metadata_json: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime


class AIConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    language: str
    crop_diagnosis_id: uuid.UUID | None = None
    created_at: datetime
    updated_at: datetime


class AgriBotChatOut(BaseModel):
    conversation_id: uuid.UUID
    user_message: AIMessageOut
    assistant_message: AIMessageOut
    source: str
    mode: str


# --- Experts & Consultations ---
class ExpertDirectoryItem(BaseModel):
    user_id: uuid.UUID
    full_name: str
    email: str
    specialization: str
    qualification: str | None = None
    experience_years: int
    languages: list[str]
    bio: str | None = None
    verified: bool
    rating: float
    consultation_count: int


class ConsultationCreate(BaseModel):
    expert_id: uuid.UUID | None = None
    diagnosis_id: uuid.UUID | None = None
    crop_type: str = Field(min_length=2, max_length=80)
    topic: str = Field(min_length=3, max_length=180)
    description: str = Field(min_length=5, max_length=3000)
    call_type: Literal["chat", "voice", "video"] = "chat"


class ConsultationStatusUpdate(BaseModel):
    status: Literal["pending", "accepted", "in_progress", "completed", "cancelled"]
    call_type: Literal["chat", "voice", "video"] | None = None


class ConsultationMessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=3000)
    message_type: Literal["text", "image", "call_event"] = "text"
    attachment_url: str | None = None


class ConsultationMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    consultation_id: uuid.UUID
    sender_id: uuid.UUID
    sender_name: str = ""
    sender_role: str = ""
    message_type: str
    content: str
    attachment_url: str | None = None
    created_at: datetime


class ConsultationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    farmer_id: uuid.UUID
    farmer_name: str = ""
    expert_id: uuid.UUID | None = None
    expert_name: str | None = None
    diagnosis_id: uuid.UUID | None = None
    crop_type: str
    topic: str
    description: str
    status: str
    call_type: str
    call_room_id: str | None = None
    scheduled_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


# --- Notifications & Farming Tips ---
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    body: str
    category: str
    is_read: bool
    link: str | None = None
    created_at: datetime


class FarmingTipCreate(BaseModel):
    title_en: str = Field(min_length=3, max_length=200)
    title_te: str = Field(min_length=3, max_length=200)
    content_en: str = Field(min_length=10, max_length=5000)
    content_te: str = Field(min_length=10, max_length=5000)
    crop_type: str | None = Field(default=None, max_length=80)
    season: str = Field(default="All Seasons", max_length=60)
    category: str = Field(default="General", max_length=60)
    is_published: bool = True


class FarmingTipUpdate(BaseModel):
    title_en: str | None = Field(default=None, min_length=3, max_length=200)
    title_te: str | None = Field(default=None, min_length=3, max_length=200)
    content_en: str | None = Field(default=None, min_length=10, max_length=5000)
    content_te: str | None = Field(default=None, min_length=10, max_length=5000)
    crop_type: str | None = None
    season: str | None = None
    category: str | None = None
    is_published: bool | None = None


class FarmingTipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title_en: str
    title_te: str
    content_en: str
    content_te: str
    crop_type: str | None = None
    season: str
    category: str
    is_published: bool
    created_at: datetime
    updated_at: datetime


# --- Admin ---
class VerificationDecisionIn(BaseModel):
    decision: Literal["approved", "rejected"]
    notes: str | None = Field(default=None, max_length=1000)


class UserStatusUpdateIn(BaseModel):
    is_active: bool
