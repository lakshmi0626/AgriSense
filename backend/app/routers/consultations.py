from collections import defaultdict
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.security import decode_token, get_current_user
from app.db.models import (
    Consultation,
    ConsultationMessage,
    CropDiagnosis,
    ExpertProfile,
    Notification,
    User,
)
from app.db.session import SessionLocal, get_db
from app.schemas.domain import (
    ConsultationCreate,
    ConsultationMessageCreate,
    ConsultationMessageOut,
    ConsultationOut,
    ConsultationStatusUpdate,
    ExpertDirectoryItem,
)

router = APIRouter(tags=["Experts & Consultations"])


class ConnectionManager:
    """In-memory WebSocket room manager for consultation live chat and WebRTC signaling."""

    def __init__(self) -> None:
        self.rooms: dict[str, list[WebSocket]] = defaultdict(list)

    async def connect(self, room_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms[room_id].append(websocket)

    def disconnect(self, room_id: str, websocket: WebSocket) -> None:
        if websocket in self.rooms[room_id]:
            self.rooms[room_id].remove(websocket)
        if not self.rooms[room_id]:
            self.rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict, sender: WebSocket | None = None) -> None:
        for ws in list(self.rooms.get(room_id, [])):
            if sender is not None and ws is sender:
                continue
            try:
                await ws.send_json(payload)
            except Exception:
                self.disconnect(room_id, ws)


ws_manager = ConnectionManager()


def _serialize_consultation(c: Consultation, db: Session) -> ConsultationOut:
    farmer = db.get(User, c.farmer_id)
    expert = db.get(User, c.expert_id) if c.expert_id else None
    return ConsultationOut(
        id=c.id,
        farmer_id=c.farmer_id,
        farmer_name=farmer.full_name if farmer else "Farmer",
        expert_id=c.expert_id,
        expert_name=expert.full_name if expert else None,
        diagnosis_id=c.diagnosis_id,
        crop_type=c.crop_type,
        topic=c.topic,
        description=c.description,
        status=c.status,
        call_type=c.call_type,
        call_room_id=c.call_room_id,
        scheduled_at=c.scheduled_at,
        created_at=c.created_at,
        updated_at=c.updated_at,
    )


def _assert_consultation_access(c: Consultation, user: User) -> None:
    if user.role == "admin":
        return
    if c.farmer_id == user.id:
        return
    if user.role == "expert" and (c.expert_id == user.id or c.expert_id is None):
        return
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")


@router.get("/experts", response_model=list[ExpertDirectoryItem])
def list_verified_experts(
    q: str | None = Query(default=None, max_length=120),
    specialization: str | None = Query(default=None, max_length=120),
    language: str | None = Query(default=None, max_length=10),
    db: Session = Depends(get_db),
):
    """Return ONLY administrator-verified agriculture experts with search & filtering."""
    stmt = (
        select(User)
        .join(ExpertProfile, ExpertProfile.user_id == User.id)
        .options(joinedload(User.expert_profile))
        .where(
            User.role == "expert",
            User.is_active.is_(True),
            ExpertProfile.verified.is_(True),
        )
        .order_by(ExpertProfile.rating.desc(), ExpertProfile.experience_years.desc())
    )
    if q:
        term = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                User.full_name.ilike(term),
                ExpertProfile.specialization.ilike(term),
                ExpertProfile.bio.ilike(term),
            )
        )
    if specialization:
        stmt = stmt.where(ExpertProfile.specialization.ilike(f"%{specialization.strip()}%"))

    users = db.execute(stmt).scalars().all()
    items: list[ExpertDirectoryItem] = []
    for u in users:
        prof = u.expert_profile
        if not prof:
            continue
        if language and language not in (prof.languages or []):
            continue
        items.append(
            ExpertDirectoryItem(
                user_id=u.id,
                full_name=u.full_name,
                email=u.email,
                specialization=prof.specialization,
                qualification=prof.qualification,
                experience_years=prof.experience_years,
                languages=prof.languages or ["en"],
                bio=prof.bio,
                verified=prof.verified,
                rating=prof.rating,
                consultation_count=prof.consultation_count,
            )
        )
    return items


@router.get("/experts/{expert_id}", response_model=ExpertDirectoryItem)
def get_verified_expert(expert_id: uuid.UUID, db: Session = Depends(get_db)):
    user = db.execute(
        select(User)
        .join(ExpertProfile, ExpertProfile.user_id == User.id)
        .options(joinedload(User.expert_profile))
        .where(User.id == expert_id, User.role == "expert", ExpertProfile.verified.is_(True))
    ).scalar_one_or_none()
    if not user or not user.expert_profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Verified expert not found")
    prof = user.expert_profile
    return ExpertDirectoryItem(
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        specialization=prof.specialization,
        qualification=prof.qualification,
        experience_years=prof.experience_years,
        languages=prof.languages or ["en"],
        bio=prof.bio,
        verified=prof.verified,
        rating=prof.rating,
        consultation_count=prof.consultation_count,
    )


@router.post("/consultations", response_model=ConsultationOut, status_code=status.HTTP_201_CREATED)
def create_consultation(
    payload: ConsultationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.expert_id:
        expert = db.execute(
            select(User)
            .join(ExpertProfile, ExpertProfile.user_id == User.id)
            .where(
                User.id == payload.expert_id,
                User.role == "expert",
                ExpertProfile.verified.is_(True),
            )
        ).scalar_one_or_none()
        if not expert:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected expert is not verified or does not exist",
            )

    if payload.diagnosis_id:
        diag = db.get(CropDiagnosis, payload.diagnosis_id)
        if not diag:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnosis not found")

    consultation = Consultation(
        farmer_id=current_user.id,
        expert_id=payload.expert_id,
        diagnosis_id=payload.diagnosis_id,
        crop_type=payload.crop_type.strip(),
        topic=payload.topic.strip(),
        description=payload.description.strip(),
        status="pending",
        call_type=payload.call_type,
        call_room_id=f"agrisense-room-{uuid.uuid4().hex[:12]}",
    )
    db.add(consultation)
    db.flush()

    db.add(
        ConsultationMessage(
            consultation_id=consultation.id,
            sender_id=current_user.id,
            message_type="text",
            content=payload.description.strip(),
        )
    )

    if payload.expert_id:
        db.add(
            Notification(
                user_id=payload.expert_id,
                title=f"New Consultation Request ({payload.crop_type})",
                body=f"{current_user.full_name}: {payload.topic}",
                category="consultation",
                link="/experts",
            )
        )

    db.commit()
    db.refresh(consultation)
    return _serialize_consultation(consultation, db)


@router.get("/consultations", response_model=list[ConsultationOut])
def list_consultations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(Consultation).order_by(Consultation.updated_at.desc())
    if current_user.role == "farmer":
        stmt = stmt.where(Consultation.farmer_id == current_user.id)
    elif current_user.role == "expert":
        stmt = stmt.where(
            or_(
                Consultation.expert_id == current_user.id,
                Consultation.expert_id.is_(None),
            )
        )
    rows = db.execute(stmt.limit(100)).scalars().all()
    return [_serialize_consultation(c, db) for c in rows]


@router.patch("/consultations/{consultation_id}/status", response_model=ConsultationOut)
def update_consultation_status(
    consultation_id: uuid.UUID,
    payload: ConsultationStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    consultation = db.get(Consultation, consultation_id)
    if not consultation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Consultation not found")
    _assert_consultation_access(consultation, current_user)

    if current_user.role == "expert":
        prof = db.get(ExpertProfile, current_user.id)
        if not prof or not prof.verified:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only verified experts can accept or manage consultations",
            )
        if consultation.expert_id is None and payload.status in {"accepted", "in_progress"}:
            consultation.expert_id = current_user.id
        if payload.status == "completed" and consultation.status != "completed":
            prof.consultation_count += 1

    consultation.status = payload.status
    if payload.call_type is not None:
        consultation.call_type = payload.call_type

    if payload.status in {"accepted", "in_progress", "completed"} and consultation.farmer_id != current_user.id:
        db.add(
            Notification(
                user_id=consultation.farmer_id,
                title=f"Consultation {payload.status.replace('_', ' ').title()}",
                body=f"Your {consultation.crop_type} consultation '{consultation.topic}' is now {payload.status}.",
                category="consultation",
                link="/experts",
            )
        )

    db.commit()
    db.refresh(consultation)
    return _serialize_consultation(consultation, db)


@router.get("/consultations/{consultation_id}/messages", response_model=list[ConsultationMessageOut])
def get_consultation_messages(
    consultation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    consultation = db.get(Consultation, consultation_id)
    if not consultation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Consultation not found")
    _assert_consultation_access(consultation, current_user)

    rows = (
        db.execute(
            select(ConsultationMessage)
            .where(ConsultationMessage.consultation_id == consultation.id)
            .order_by(ConsultationMessage.created_at.asc())
        )
        .scalars()
        .all()
    )
    out = []
    for m in rows:
        sender = db.get(User, m.sender_id)
        out.append(
            ConsultationMessageOut(
                id=m.id,
                consultation_id=m.consultation_id,
                sender_id=m.sender_id,
                sender_name=sender.full_name if sender else "User",
                sender_role=sender.role if sender else "farmer",
                message_type=m.message_type,
                content=m.content,
                attachment_url=m.attachment_url,
                created_at=m.created_at,
            )
        )
    return out


@router.post(
    "/consultations/{consultation_id}/messages",
    response_model=ConsultationMessageOut,
    status_code=status.HTTP_201_CREATED,
)
async def send_consultation_message(
    consultation_id: uuid.UUID,
    payload: ConsultationMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    consultation = db.get(Consultation, consultation_id)
    if not consultation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Consultation not found")
    _assert_consultation_access(consultation, current_user)

    msg = ConsultationMessage(
        consultation_id=consultation.id,
        sender_id=current_user.id,
        message_type=payload.message_type,
        content=payload.content.strip(),
        attachment_url=payload.attachment_url,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    serialized = ConsultationMessageOut(
        id=msg.id,
        consultation_id=msg.consultation_id,
        sender_id=msg.sender_id,
        sender_name=current_user.full_name,
        sender_role=current_user.role,
        message_type=msg.message_type,
        content=msg.content,
        attachment_url=msg.attachment_url,
        created_at=msg.created_at,
    )

    await ws_manager.broadcast(
        str(consultation.id),
        {"type": "chat_message", "message": serialized.model_dump(mode="json")},
    )
    return serialized


@router.websocket("/ws/consultations/{consultation_id}")
async def consultation_websocket(websocket: WebSocket, consultation_id: uuid.UUID, token: str):
    """WebSocket endpoint for real-time consultation chat and WebRTC voice/video signaling."""
    try:
        payload = decode_token(token, expected_type="access")
        user_id = uuid.UUID(payload["sub"])
    except Exception:
        await websocket.close(code=1008)
        return

    db_gen = websocket.app.dependency_overrides.get(get_db, get_db)()
    db = next(db_gen)
    try:
        user = db.get(User, user_id)
        consultation = db.get(Consultation, consultation_id)
        if not user or not consultation:
            await websocket.close(code=1008)
            return
        try:
            _assert_consultation_access(consultation, user)
        except HTTPException:
            await websocket.close(code=1008)
            return
        user_name = user.full_name
        user_role = user.role
    finally:
        try:
            next(db_gen)
        except StopIteration:
            pass

    room_id = str(consultation_id)
    await ws_manager.connect(room_id, websocket)
    await ws_manager.broadcast(
        room_id,
        {"type": "peer_joined", "user_id": str(user_id), "name": user_name, "role": user_role},
        sender=websocket,
    )
    try:
        while True:
            data = await websocket.receive_json()
            data["sender_id"] = str(user_id)
            data["sender_name"] = user_name
            await ws_manager.broadcast(room_id, data, sender=websocket)
    except WebSocketDisconnect:
        ws_manager.disconnect(room_id, websocket)
        await ws_manager.broadcast(
            room_id,
            {"type": "peer_left", "user_id": str(user_id), "name": user_name},
        )
