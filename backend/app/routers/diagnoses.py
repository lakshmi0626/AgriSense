import hashlib
from io import BytesIO
from pathlib import Path
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse
import httpx
from PIL import Image
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.core.security import get_current_user
from app.db.models import Crop, CropDiagnosis, Notification, UploadedImage, User
from app.db.session import get_db
from app.schemas.domain import CropDiagnosisOut

router = APIRouter(tags=["Crop Doctor & Diagnoses"])
settings = get_settings()

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


def _to_diagnosis_out(d: CropDiagnosis) -> CropDiagnosisOut:
    return CropDiagnosisOut(
        id=d.id,
        farmer_id=d.farmer_id,
        crop_id=d.crop_id,
        image_id=d.image_id,
        image_url=f"{settings.API_V1_PREFIX}/uploads/{d.image_id}",
        crop_type=d.crop_type,
        predicted_disease=d.predicted_disease,
        confidence=d.confidence,
        is_uncertain=d.is_uncertain,
        severity=d.severity,
        symptoms=d.symptoms or [],
        possible_causes=d.possible_causes or [],
        preventive_measures=d.preventive_measures or [],
        treatment_guidance=d.treatment_guidance or [],
        model_name=d.model_name,
        raw_predictions=d.raw_predictions or [],
        notes=d.notes,
        created_at=d.created_at,
    )


async def call_ai_disease_detector(
    content: bytes,
    filename: str,
    content_type: str,
    crop_type: str,
    language: str,
) -> dict:
    """Send validated leaf image to the AI service for OpenCV + PyTorch classification."""
    ai_url = get_settings().AI_SERVICE_URL.rstrip("/")
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            f"{ai_url}/disease-detect",
            files={"file": (filename, content, content_type)},
            data={"crop_type": crop_type, "language": language},
        )
    if resp.status_code >= 400:
        detail = resp.text
        try:
            detail = resp.json().get("detail", detail)
        except Exception:
            pass
        raise HTTPException(status_code=resp.status_code, detail=detail)
    return resp.json()


@router.post("/diagnoses/analyze", response_model=CropDiagnosisOut, status_code=status.HTTP_201_CREATED)
@limiter.limit("30/minute")
async def analyze_crop_image(
    request: Request,
    file: UploadFile = File(...),
    crop_type: str = Form(...),
    crop_id: uuid.UUID | None = Form(default=None),
    language: str = Form("en"),
    notes: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Validate uploaded leaf photo, store securely, run AI disease detection, and persist diagnosis."""
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only JPG, PNG, or WEBP leaf images are allowed",
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")
    if len(content) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Image must be 5 MB or smaller",
        )

    try:
        with Image.open(BytesIO(content)) as img:
            img.verify()
        with Image.open(BytesIO(content)) as img_dim:
            width, height = img_dim.size
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is corrupted or not a valid image",
        ) from exc

    if crop_id is not None:
        crop = db.get(Crop, crop_id)
        if not crop or (crop.farmer_id != current_user.id and current_user.role != "admin"):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected crop not found")

    lang = "te" if language == "te" else "en"
    safe_ext = ALLOWED_IMAGE_TYPES[content_type]
    stored_filename = f"{uuid.uuid4().hex}{safe_ext}"
    upload_root = Path(settings.UPLOAD_DIR)
    upload_root.mkdir(parents=True, exist_ok=True)
    storage_path = (upload_root / stored_filename).resolve()
    if upload_root.resolve() not in storage_path.parents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file path")

    try:
        ai_result = await call_ai_disease_detector(
            content=content,
            filename=stored_filename,
            content_type=content_type,
            crop_type=crop_type,
            language=lang,
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI disease detection service is currently unavailable",
        ) from exc

    storage_path.write_bytes(content)
    sha256_hash = hashlib.sha256(content).hexdigest()

    uploaded = UploadedImage(
        user_id=current_user.id,
        original_filename=(file.filename or stored_filename)[:255],
        stored_filename=stored_filename,
        storage_path=str(storage_path),
        content_type=content_type,
        size_bytes=len(content),
        sha256_hash=sha256_hash,
        width=width,
        height=height,
    )
    db.add(uploaded)
    db.flush()

    symptoms = ai_result.get("symptoms_te" if lang == "te" else "symptoms", [])
    causes = ai_result.get("possible_causes_te" if lang == "te" else "possible_causes", [])
    prevention = ai_result.get("preventive_measures_te" if lang == "te" else "preventive_measures", [])
    treatment = ai_result.get("treatment_guidance_te" if lang == "te" else "treatment_guidance", [])
    predicted_disease = (
        ai_result.get("predicted_disease_te")
        if lang == "te" and ai_result.get("predicted_disease_te")
        else ai_result.get("predicted_disease", "Unknown")
    )

    diagnosis = CropDiagnosis(
        farmer_id=current_user.id,
        crop_id=crop_id,
        image_id=uploaded.id,
        crop_type=crop_type.strip(),
        predicted_disease=predicted_disease,
        confidence=float(ai_result.get("confidence", 0.0)),
        is_uncertain=bool(ai_result.get("is_uncertain", True)),
        severity=str(ai_result.get("severity", "moderate")),
        symptoms=symptoms,
        possible_causes=causes,
        preventive_measures=prevention,
        treatment_guidance=treatment,
        model_name=str(ai_result.get("model_name", "unknown")),
        raw_predictions=ai_result.get("top_predictions", []),
        notes=notes,
    )
    db.add(diagnosis)

    if diagnosis.is_uncertain or diagnosis.severity == "high":
        db.add(
            Notification(
                user_id=current_user.id,
                title=f"Crop Doctor Alert: {diagnosis.crop_type}",
                body=(
                    "Confidence was low — we recommend contacting a verified Agriculture Expert."
                    if diagnosis.is_uncertain
                    else f"{diagnosis.predicted_disease} detected with high severity. Consider consulting an expert."
                ),
                category="diagnosis",
                link="/experts",
            )
        )

    db.commit()
    db.refresh(diagnosis)
    return _to_diagnosis_out(diagnosis)


@router.get("/diagnoses", response_model=list[CropDiagnosisOut])
def list_diagnoses(
    crop_id: uuid.UUID | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List crop disease diagnoses for the logged-in farmer (or all for admin/expert)."""
    stmt = select(CropDiagnosis).order_by(CropDiagnosis.created_at.desc())
    if current_user.role == "farmer":
        stmt = stmt.where(CropDiagnosis.farmer_id == current_user.id)
    if crop_id is not None:
        stmt = stmt.where(CropDiagnosis.crop_id == crop_id)
    rows = db.execute(stmt.limit(100)).scalars().all()
    return [_to_diagnosis_out(row) for row in rows]


@router.get("/diagnoses/{diagnosis_id}", response_model=CropDiagnosisOut)
def get_diagnosis(
    diagnosis_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    diagnosis = db.get(CropDiagnosis, diagnosis_id)
    if not diagnosis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnosis not found")
    if current_user.role == "farmer" and diagnosis.farmer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return _to_diagnosis_out(diagnosis)


@router.get("/uploads/{image_id}")
def get_uploaded_image(
    image_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Serve stored leaf images only to owner, experts, or admins."""
    image = db.get(UploadedImage, image_id)
    if not image:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")
    if current_user.role == "farmer" and image.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    file_path = Path(image.storage_path)
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image file missing on disk")
    return FileResponse(path=file_path, media_type=image.content_type)
