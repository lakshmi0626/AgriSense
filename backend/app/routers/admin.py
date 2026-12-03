from datetime import datetime, timezone
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.security import require_roles
from app.db.models import (
    Consultation,
    Crop,
    CropDiagnosis,
    ExpertProfile,
    ExpertVerification,
    FarmingTip,
    Notification,
    User,
)
from app.db.session import get_db
from app.routers.consultations import _serialize_consultation
from app.schemas.auth import UserOut
from app.schemas.domain import (
    ConsultationOut,
    FarmingTipCreate,
    FarmingTipOut,
    FarmingTipUpdate,
    UserStatusUpdateIn,
    VerificationDecisionIn,
)

router = APIRouter(prefix="/admin", tags=["Administrator"])
admin_dep = require_roles("admin")


@router.get("/stats")
def get_admin_stats(
    _admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    """Aggregate real database statistics for the Administrator dashboard."""
    total_farmers = db.execute(select(func.count(User.id)).where(User.role == "farmer")).scalar_one()
    total_experts = db.execute(select(func.count(User.id)).where(User.role == "expert")).scalar_one()
    verified_experts = db.execute(
        select(func.count(ExpertProfile.user_id)).where(ExpertProfile.verified.is_(True))
    ).scalar_one()
    pending_verifications = db.execute(
        select(func.count(ExpertVerification.id)).where(ExpertVerification.status == "pending")
    ).scalar_one()
    total_crops = db.execute(select(func.count(Crop.id))).scalar_one()
    total_diagnoses = db.execute(select(func.count(CropDiagnosis.id))).scalar_one()
    uncertain_diagnoses = db.execute(
        select(func.count(CropDiagnosis.id)).where(CropDiagnosis.is_uncertain.is_(True))
    ).scalar_one()
    total_consultations = db.execute(select(func.count(Consultation.id))).scalar_one()
    pending_consultations = db.execute(
        select(func.count(Consultation.id)).where(Consultation.status == "pending")
    ).scalar_one()

    crop_breakdown_rows = db.execute(
        select(CropDiagnosis.crop_type, func.count(CropDiagnosis.id))
        .group_by(CropDiagnosis.crop_type)
        .order_by(func.count(CropDiagnosis.id).desc())
    ).all()
    disease_breakdown_rows = db.execute(
        select(CropDiagnosis.predicted_disease, func.count(CropDiagnosis.id))
        .group_by(CropDiagnosis.predicted_disease)
        .order_by(func.count(CropDiagnosis.id).desc())
        .limit(8)
    ).all()

    return {
        "farmers_count": int(total_farmers),
        "experts_count": int(total_experts),
        "verified_experts_count": int(verified_experts),
        "pending_verifications_count": int(pending_verifications),
        "crops_count": int(total_crops),
        "diagnoses_count": int(total_diagnoses),
        "uncertain_diagnoses_count": int(uncertain_diagnoses),
        "consultations_count": int(total_consultations),
        "pending_consultations_count": int(pending_consultations),
        "diagnoses_by_crop": [{"crop": r[0], "count": int(r[1])} for r in crop_breakdown_rows],
        "top_diseases": [{"disease": r[0], "count": int(r[1])} for r in disease_breakdown_rows],
    }


@router.get("/users", response_model=list[UserOut])
def list_users(
    role: str | None = None,
    _admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    stmt = (
        select(User)
        .options(joinedload(User.farmer_profile), joinedload(User.expert_profile))
        .order_by(User.created_at.desc())
    )
    if role:
        stmt = stmt.where(User.role == role)
    return db.execute(stmt.limit(200)).scalars().all()


@router.patch("/users/{user_id}", response_model=UserOut)
def toggle_user_status(
    user_id: uuid.UUID,
    payload: UserStatusUpdateIn,
    admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    user = db.execute(
        select(User)
        .options(joinedload(User.farmer_profile), joinedload(User.expert_profile))
        .where(User.id == user_id)
    ).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.id == admin.id and not payload.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate own admin account")
    user.is_active = payload.is_active
    db.commit()
    db.refresh(user)
    return user


@router.get("/expert-verifications")
def list_expert_verifications(
    status_filter: str | None = None,
    _admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    stmt = select(ExpertVerification).order_by(ExpertVerification.created_at.desc())
    if status_filter:
        stmt = stmt.where(ExpertVerification.status == status_filter)
    rows = db.execute(stmt.limit(100)).scalars().all()
    items = []
    for v in rows:
        expert = db.get(User, v.expert_id)
        prof = db.get(ExpertProfile, v.expert_id)
        items.append(
            {
                "id": str(v.id),
                "expert_id": str(v.expert_id),
                "expert_name": expert.full_name if expert else "Unknown",
                "expert_email": expert.email if expert else "",
                "specialization": prof.specialization if prof else "",
                "qualification": prof.qualification if prof else None,
                "experience_years": prof.experience_years if prof else 0,
                "license_number": v.license_number,
                "notes": v.notes,
                "status": v.status,
                "reviewed_at": v.reviewed_at.isoformat() if v.reviewed_at else None,
                "created_at": v.created_at.isoformat(),
            }
        )
    return items


@router.post("/expert-verifications/{verification_id}/decision")
def decide_expert_verification(
    verification_id: uuid.UUID,
    payload: VerificationDecisionIn,
    admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    verification = db.get(ExpertVerification, verification_id)
    if not verification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Verification record not found")

    verification.status = payload.decision
    verification.reviewed_by = admin.id
    verification.reviewed_at = datetime.now(timezone.utc)
    if payload.notes:
        verification.notes = payload.notes

    expert_profile = db.get(ExpertProfile, verification.expert_id)
    if expert_profile:
        expert_profile.verified = payload.decision == "approved"

    db.add(
        Notification(
            user_id=verification.expert_id,
            title=f"Expert Verification {payload.decision.title()}",
            body=(
                "Your Agriculture Expert profile is now verified and visible to farmers."
                if payload.decision == "approved"
                else f"Your verification request was rejected. {payload.notes or ''}"
            ),
            category="verification",
            link="/profile",
        )
    )
    db.commit()
    return {"id": str(verification.id), "status": verification.status, "verified": payload.decision == "approved"}


@router.get("/consultations", response_model=list[ConsultationOut])
def admin_list_consultations(
    _admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    rows = db.execute(select(Consultation).order_by(Consultation.updated_at.desc()).limit(200)).scalars().all()
    return [_serialize_consultation(c, db) for c in rows]


@router.get("/farming-tips", response_model=list[FarmingTipOut])
def admin_list_tips(
    _admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    return db.execute(select(FarmingTip).order_by(FarmingTip.created_at.desc())).scalars().all()


@router.post("/farming-tips", response_model=FarmingTipOut, status_code=status.HTTP_201_CREATED)
def admin_create_tip(
    payload: FarmingTipCreate,
    admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    tip = FarmingTip(**payload.model_dump(), created_by=admin.id)
    db.add(tip)
    db.commit()
    db.refresh(tip)
    return tip


@router.put("/farming-tips/{tip_id}", response_model=FarmingTipOut)
def admin_update_tip(
    tip_id: uuid.UUID,
    payload: FarmingTipUpdate,
    _admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    tip = db.get(FarmingTip, tip_id)
    if not tip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farming tip not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(tip, field, value)
    db.commit()
    db.refresh(tip)
    return tip


@router.delete("/farming-tips/{tip_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_tip(
    tip_id: uuid.UUID,
    _admin: User = Depends(admin_dep),
    db: Session = Depends(get_db),
):
    tip = db.get(FarmingTip, tip_id)
    if not tip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farming tip not found")
    db.delete(tip)
    db.commit()
