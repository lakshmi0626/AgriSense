import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.models import FarmingTip, Notification, User
from app.db.session import get_db
from app.schemas.domain import FarmingTipOut, NotificationOut

router = APIRouter(tags=["Notifications & Farming Tips"])


@router.get("/notifications", response_model=list[NotificationOut])
def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.execute(
            select(Notification)
            .where(Notification.user_id == current_user.id)
            .order_by(Notification.created_at.desc())
            .limit(40)
        )
        .scalars()
        .all()
    )


@router.patch("/notifications/{notification_id}/read", response_model=NotificationOut)
def mark_notification_read(
    notification_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = db.get(Notification, notification_id)
    if not notif or notif.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return notif


@router.post("/notifications/read-all")
def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notifs = (
        db.execute(
            select(Notification).where(
                Notification.user_id == current_user.id,
                Notification.is_read.is_(False),
            )
        )
        .scalars()
        .all()
    )
    for n in notifs:
        n.is_read = True
    db.commit()
    return {"marked_read": len(notifs)}


@router.get("/farming-tips", response_model=list[FarmingTipOut])
def list_farming_tips(
    season: str | None = Query(default=None),
    crop_type: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = select(FarmingTip).where(FarmingTip.is_published.is_(True)).order_by(FarmingTip.created_at.desc())
    if season:
        stmt = stmt.where(FarmingTip.season.ilike(f"%{season.strip()}%"))
    if crop_type:
        stmt = stmt.where(FarmingTip.crop_type.ilike(f"%{crop_type.strip()}%"))
    return db.execute(stmt.limit(50)).scalars().all()
