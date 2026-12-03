import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.db.models import ExpertProfile, ExpertVerification, FarmerProfile, Notification, User
from app.db.session import get_db
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UpdateProfileRequest,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])
settings = get_settings()


def _load_user_with_profiles(db: Session, user_id: uuid.UUID) -> User:
    stmt = (
        select(User)
        .options(joinedload(User.farmer_profile), joinedload(User.expert_profile))
        .where(User.id == user_id)
    )
    user = db.execute(stmt).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.RATE_LIMIT_AUTH)
def register(request: Request, payload: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new Farmer or Agriculture Expert account."""
    normalized_email = payload.email.strip().lower()
    normalized_phone = payload.phone.strip() if payload.phone else None

    existing_email = db.execute(select(User).where(User.email == normalized_email)).scalar_one_or_none()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    if normalized_phone:
        existing_phone = db.execute(select(User).where(User.phone == normalized_phone)).scalar_one_or_none()
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this phone number already exists",
            )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        phone=normalized_phone,
        password_hash=hash_password(payload.password),
        role=payload.role,
        preferred_language=payload.preferred_language,
        is_active=True,
    )
    db.add(user)
    db.flush()

    if payload.role == "farmer":
        db.add(
            FarmerProfile(
                user_id=user.id,
                village=payload.village,
                district=payload.district,
                state=payload.state or "Andhra Pradesh",
                preferred_crops=[],
            )
        )
        db.add(
            Notification(
                user_id=user.id,
                title="Welcome to AgriSense",
                body="Scan your crop leaves with Crop Doctor or ask AgriBot in Telugu or English.",
                category="welcome",
                link="/crop-doctor",
            )
        )
    elif payload.role == "expert":
        db.add(
            ExpertProfile(
                user_id=user.id,
                specialization=payload.specialization or "Plant Pathology & Crop Advisory",
                qualification=payload.qualification,
                experience_years=payload.experience_years,
                languages=[payload.preferred_language, "en"] if payload.preferred_language != "en" else ["en", "te"],
                bio=payload.bio,
                verified=False,
            )
        )
        db.add(
            ExpertVerification(
                expert_id=user.id,
                license_number=payload.license_number,
                notes="Initial registration verification pending administrator review.",
                status="pending",
            )
        )
        db.add(
            Notification(
                user_id=user.id,
                title="Verification Pending",
                body="Your Agriculture Expert profile is awaiting administrator verification.",
                category="verification",
                link="/profile",
            )
        )

    db.commit()
    loaded = _load_user_with_profiles(db, user.id)
    return TokenResponse(
        access_token=create_access_token(loaded.id, loaded.role),
        refresh_token=create_refresh_token(loaded.id, loaded.role),
        user=UserOut.model_validate(loaded),
    )


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.RATE_LIMIT_AUTH)
def login(request: Request, payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate with email or phone number and password."""
    identifier = payload.identifier.strip()
    stmt = (
        select(User)
        .options(joinedload(User.farmer_profile), joinedload(User.expert_profile))
        .where(or_(User.email == identifier.lower(), User.phone == identifier))
    )
    user = db.execute(stmt).scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/phone or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been deactivated. Please contact support.",
        )

    return TokenResponse(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
        user=UserOut.model_validate(user),
    )


@router.post("/refresh", response_model=TokenResponse)
@limiter.limit(settings.RATE_LIMIT_AUTH)
def refresh_tokens(request: Request, payload: RefreshRequest, db: Session = Depends(get_db)):
    """Exchange a valid refresh token for a fresh access/refresh token pair."""
    decoded = decode_token(payload.refresh_token, expected_type="refresh")
    try:
        user_id = uuid.UUID(decoded["sub"])
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc

    user = _load_user_with_profiles(db, user_id)
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is inactive")

    return TokenResponse(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
        user=UserOut.model_validate(user),
    )


@router.get("/me", response_model=UserOut)
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return the authenticated user's profile and role metadata."""
    return _load_user_with_profiles(db, current_user.id)


@router.put("/me", response_model=UserOut)
def update_me(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the authenticated user's profile fields."""
    user = _load_user_with_profiles(db, current_user.id)

    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.preferred_language is not None:
        user.preferred_language = payload.preferred_language
    if payload.phone is not None:
        clean_phone = payload.phone.strip()
        existing = db.execute(
            select(User).where(User.phone == clean_phone, User.id != user.id)
        ).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone number already in use")
        user.phone = clean_phone

    if user.role == "farmer":
        profile = user.farmer_profile or FarmerProfile(user_id=user.id)
        if user.farmer_profile is None:
            db.add(profile)
        if payload.village is not None:
            profile.village = payload.village
        if payload.district is not None:
            profile.district = payload.district
        if payload.state is not None:
            profile.state = payload.state
        if payload.preferred_crops is not None:
            profile.preferred_crops = payload.preferred_crops
        if payload.latitude is not None:
            profile.latitude = payload.latitude
        if payload.longitude is not None:
            profile.longitude = payload.longitude

    elif user.role == "expert":
        profile = user.expert_profile or ExpertProfile(
            user_id=user.id, specialization="Plant Pathology & Crop Advisory"
        )
        if user.expert_profile is None:
            db.add(profile)
        if payload.specialization is not None:
            profile.specialization = payload.specialization
        if payload.qualification is not None:
            profile.qualification = payload.qualification
        if payload.experience_years is not None:
            profile.experience_years = payload.experience_years
        if payload.bio is not None:
            profile.bio = payload.bio
        if payload.languages is not None:
            profile.languages = payload.languages

    db.commit()
    return _load_user_with_profiles(db, user.id)
