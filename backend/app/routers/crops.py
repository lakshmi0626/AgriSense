import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.models import Crop, CropDiagnosis, User
from app.db.session import get_db
from app.schemas.domain import CropCreate, CropDiagnosisOut, CropOut, CropUpdate
from app.routers.diagnoses import _to_diagnosis_out

router = APIRouter(prefix="/crops", tags=["My Crops"])

CROP_GUIDANCE = {
    "Rice": {
        "en": "Maintain 2-5 cm shallow water, apply nitrogen in 3 split doses, and scout weekly for blast and brown spot.",
        "te": "పొలంలో 2-5 సెం.మీ నీరు ఉంచి, నత్రజనిని 3 విడతల్లో వేయండి. వారానికొకసారి అగ్గి తెగులు పరిశీలించండి.",
    },
    "Tomato": {
        "en": "Mulch around the root zone, stake plants for airflow, and water in the morning to avoid blight.",
        "te": "మొక్కల చుట్టూ మల్చింగ్ వేసి కర్రలతో ఊతం ఇవ్వండి. ఉదయం మాత్రమే వేరుభాగంలో నీరు పెట్టండి.",
    },
    "Cotton": {
        "en": "Ensure good field drainage, monitor undersides of leaves for whiteflies, and rotate with pulses.",
        "te": "పొలంలో నీరు నిలవకుండా చూడండి, ఆకుల కింది భాగంలో తెల్లదోమను గమనించండి.",
    },
    "Chilli": {
        "en": "Use raised beds in rainy season, place sticky traps for thrips/mites, and avoid water stress during flowering.",
        "te": "వర్షాకాలంలో ఎత్తు మడులు వేసి తామర పురుగుల కోసం పసుపు/నీలం అట్టలు వాడండి.",
    },
    "Maize": {
        "en": "Keep field weed-free in the first 35 days and monitor whorls for fall armyworm and rust.",
        "te": "మొదటి 35 రోజులు కలుపు లేకుండా ఉంచి కత్తెర పురుగు మరియు తుప్పు తెగులును గమనించండి.",
    },
    "Groundnut": {
        "en": "Apply gypsum at flowering/pegging stage and scout lower leaves for Tikka leaf spot.",
        "te": "పూత దశలో జిప్సం వేసి కింది ఆకులలో టిక్కా ఆకుమచ్చ తెగులును పరిశీలించండి.",
    },
    "Mango": {
        "en": "Prune crowded branches after harvest for sunlight and inspect panicles for powdery mildew.",
        "te": "కోత తర్వాత అదనపు కొమ్మలను కత్తిరించి పూత దశలో బూడిద తెగులును గమనించండి.",
    },
    "Banana": {
        "en": "Remove dry older leaves showing Sigatoka streaks and maintain steady drip moisture with potassium.",
        "te": "సిగటోకా మచ్చలు ఉన్న పాత ఆకులను తొలగించి పొటాష్ ఎరువులు మరియు బిందు సేద్యం ఇవ్వండి.",
    },
}


def _serialize_crop(crop: Crop, diagnosis_count: int) -> CropOut:
    return CropOut(
        id=crop.id,
        farmer_id=crop.farmer_id,
        crop_name=crop.crop_name,
        variety=crop.variety,
        sowing_date=crop.sowing_date,
        land_area_acres=float(crop.land_area_acres),
        soil_type=crop.soil_type,
        location=crop.location,
        notes=crop.notes,
        status=crop.status,
        created_at=crop.created_at,
        updated_at=crop.updated_at,
        diagnosis_count=diagnosis_count,
    )


@router.get("", response_model=list[CropOut])
def list_my_crops(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List crops belonging to the authenticated farmer (or all for admin)."""
    stmt = select(Crop).order_by(Crop.created_at.desc())
    if current_user.role != "admin":
        stmt = stmt.where(Crop.farmer_id == current_user.id)
    crops = db.execute(stmt).scalars().all()

    counts = dict(
        db.execute(
            select(CropDiagnosis.crop_id, func.count(CropDiagnosis.id))
            .where(CropDiagnosis.crop_id.is_not(None))
            .group_by(CropDiagnosis.crop_id)
        ).all()
    )
    return [_serialize_crop(c, int(counts.get(c.id, 0))) for c in crops]


@router.post("", response_model=CropOut, status_code=status.HTTP_201_CREATED)
def create_crop(
    payload: CropCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    crop = Crop(
        farmer_id=current_user.id,
        crop_name=payload.crop_name.strip(),
        variety=payload.variety.strip() if payload.variety else None,
        sowing_date=payload.sowing_date,
        land_area_acres=payload.land_area_acres,
        soil_type=payload.soil_type.strip() if payload.soil_type else None,
        location=payload.location.strip() if payload.location else None,
        notes=payload.notes,
        status="active",
    )
    db.add(crop)
    db.commit()
    db.refresh(crop)
    return _serialize_crop(crop, 0)


@router.get("/{crop_id}")
def get_crop_detail(
    crop_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return crop details, crop-specific agronomy guidance, and previous disease reports."""
    crop = db.get(Crop, crop_id)
    if not crop or (crop.farmer_id != current_user.id and current_user.role != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found")

    diagnoses = (
        db.execute(
            select(CropDiagnosis)
            .where(CropDiagnosis.crop_id == crop.id)
            .order_by(CropDiagnosis.created_at.desc())
        )
        .scalars()
        .all()
    )
    guidance = CROP_GUIDANCE.get(
        crop.crop_name,
        {
            "en": "Monitor leaf health weekly, irrigate based on soil moisture, and test soil before top-dressing.",
            "te": "వారానికొకసారి ఆకుల ఆరోగ్యాన్ని గమనించి, నేల తేమను బట్టి నీరు పెట్టండి.",
        },
    )
    return {
        "crop": _serialize_crop(crop, len(diagnoses)),
        "guidance": guidance,
        "diagnoses": [_to_diagnosis_out(d) for d in diagnoses],
    }


@router.put("/{crop_id}", response_model=CropOut)
def update_crop(
    crop_id: uuid.UUID,
    payload: CropUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    crop = db.get(Crop, crop_id)
    if not crop or (crop.farmer_id != current_user.id and current_user.role != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(crop, field, value)

    db.commit()
    db.refresh(crop)
    count = db.execute(
        select(func.count(CropDiagnosis.id)).where(CropDiagnosis.crop_id == crop.id)
    ).scalar_one()
    return _serialize_crop(crop, int(count))


@router.delete("/{crop_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_crop(
    crop_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    crop = db.get(Crop, crop_id)
    if not crop or (crop.farmer_id != current_user.id and current_user.role != "admin"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found")
    db.delete(crop)
    db.commit()
