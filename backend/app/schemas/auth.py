from datetime import datetime
from typing import Literal
import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field


RoleType = Literal["farmer", "expert", "admin"]
PublicRoleType = Literal["farmer", "expert"]
LanguageType = Literal["en", "te"]


class FarmerProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    village: str | None = None
    district: str | None = None
    state: str = "Andhra Pradesh"
    preferred_crops: list[str] = Field(default_factory=list)
    latitude: float | None = None
    longitude: float | None = None


class ExpertProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    specialization: str
    qualification: str | None = None
    experience_years: int = 0
    languages: list[str] = Field(default_factory=lambda: ["en", "te"])
    bio: str | None = None
    verified: bool = False
    rating: float = 0.0
    consultation_count: int = 0


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: str
    phone: str | None = None
    role: RoleType
    preferred_language: LanguageType
    is_active: bool
    created_at: datetime
    farmer_profile: FarmerProfileOut | None = None
    expert_profile: ExpertProfileOut | None = None


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    password: str = Field(min_length=8, max_length=128)
    role: PublicRoleType = "farmer"
    preferred_language: LanguageType = "en"

    # Optional farmer registration fields
    village: str | None = Field(default=None, max_length=120)
    district: str | None = Field(default=None, max_length=120)
    state: str = Field(default="Andhra Pradesh", max_length=120)

    # Optional expert registration fields
    specialization: str | None = Field(default=None, max_length=180)
    qualification: str | None = Field(default=None, max_length=180)
    experience_years: int = Field(default=0, ge=0, le=70)
    bio: str | None = Field(default=None, max_length=2000)
    license_number: str | None = Field(default=None, max_length=120)


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=3, max_length=180, description="Email or phone number")
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=10)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class UpdateProfileRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    preferred_language: LanguageType | None = None
    village: str | None = Field(default=None, max_length=120)
    district: str | None = Field(default=None, max_length=120)
    state: str | None = Field(default=None, max_length=120)
    preferred_crops: list[str] | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    specialization: str | None = Field(default=None, max_length=180)
    qualification: str | None = Field(default=None, max_length=180)
    experience_years: int | None = Field(default=None, ge=0, le=70)
    bio: str | None = Field(default=None, max_length=2000)
    languages: list[str] | None = None
