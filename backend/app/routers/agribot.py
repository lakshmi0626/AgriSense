import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.core.security import get_current_user
from app.db.models import AIConversation, AIMessage, CropDiagnosis, User
from app.db.session import get_db
from app.schemas.domain import AIConversationOut, AIMessageOut, AgriBotChatIn, AgriBotChatOut

router = APIRouter(prefix="/agribot", tags=["AgriBot AI Assistant"])
settings = get_settings()


async def call_ai_chat(
    message: str,
    language: str,
    history: list[dict[str, str]],
    diagnosis_context: dict | None,
) -> dict:
    ai_url = get_settings().AI_SERVICE_URL.rstrip("/")
    async with httpx.AsyncClient(timeout=25.0) as client:
        resp = await client.post(
            f"{ai_url}/chat",
            json={
                "message": message,
                "language": language,
                "history": history,
                "diagnosis_context": diagnosis_context,
            },
        )
        resp.raise_for_status()
        return resp.json()


@router.get("/suggestions")
async def get_suggested_questions(language: str = "en"):
    lang = "te" if language == "te" else "en"
    ai_url = get_settings().AI_SERVICE_URL.rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(f"{ai_url}/suggested-questions", params={"language": lang})
            resp.raise_for_status()
            return resp.json()
    except Exception:
        fallback = {
            "en": [
                "My rice leaves are turning yellow. What should I check?",
                "What fertilizer is suitable for tomato?",
                "How do I prevent pests naturally?",
                "What are the best practices for growing paddy?",
            ],
            "te": [
                "నా వరి పంట ఆకులు పసుపు రంగులోకి మారుతున్నాయి.",
                "టమాటా పంటకు ఏ ఎరువులు సరిపోతాయి?",
                "పురుగులను సహజంగా ఎలా నివారించాలి?",
                "వరి సాగులో మంచి యాజమాన్య పద్ధతులు ఏవి?",
            ],
        }
        return {"language": lang, "questions": fallback[lang]}


@router.get("/conversations", response_model=list[AIConversationOut])
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.execute(
            select(AIConversation)
            .where(AIConversation.user_id == current_user.id)
            .order_by(AIConversation.updated_at.desc())
            .limit(30)
        )
        .scalars()
        .all()
    )
    return rows


@router.get("/conversations/{conversation_id}/messages", response_model=list[AIMessageOut])
def list_conversation_messages(
    conversation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = db.get(AIConversation, conversation_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    msgs = (
        db.execute(
            select(AIMessage)
            .where(AIMessage.conversation_id == conv.id)
            .order_by(AIMessage.created_at.asc())
        )
        .scalars()
        .all()
    )
    return msgs


@router.post("/chat", response_model=AgriBotChatOut)
@limiter.limit("45/minute")
async def chat_with_agribot(
    request: Request,
    payload: AgriBotChatIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Send a question to AgriBot in Telugu or English and persist the conversation."""
    conv: AIConversation | None = None
    if payload.conversation_id:
        conv = db.get(AIConversation, payload.conversation_id)
        if not conv or conv.user_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    else:
        title = payload.message.strip()[:80]
        conv = AIConversation(
            user_id=current_user.id,
            title=title,
            language=payload.language,
            crop_diagnosis_id=payload.crop_diagnosis_id,
        )
        db.add(conv)
        db.flush()

    diag_id = payload.crop_diagnosis_id or conv.crop_diagnosis_id
    diagnosis_ctx = None
    if diag_id:
        diag = db.get(CropDiagnosis, diag_id)
        if diag and (diag.farmer_id == current_user.id or current_user.role == "admin"):
            diagnosis_ctx = {
                "crop_type": diag.crop_type,
                "predicted_disease": diag.predicted_disease,
                "confidence": diag.confidence,
                "is_uncertain": diag.is_uncertain,
                "treatment_guidance": diag.treatment_guidance,
                "preventive_measures": diag.preventive_measures,
            }

    prior_msgs = (
        db.execute(
            select(AIMessage)
            .where(AIMessage.conversation_id == conv.id)
            .order_by(AIMessage.created_at.asc())
        )
        .scalars()
        .all()
    )
    history_payload = [{"sender": m.sender, "content": m.content} for m in prior_msgs[-8:]]

    try:
        ai_reply = await call_ai_chat(
            message=payload.message.strip(),
            language=payload.language,
            history=history_payload,
            diagnosis_context=diagnosis_ctx,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AgriBot AI service is currently unavailable",
        ) from exc

    user_msg = AIMessage(
        conversation_id=conv.id,
        sender="user",
        content=payload.message.strip(),
        language=payload.language,
        voice_used=payload.voice_used,
        metadata_json={},
    )
    assistant_msg = AIMessage(
        conversation_id=conv.id,
        sender="assistant",
        content=ai_reply["answer"],
        language=payload.language,
        voice_used=False,
        metadata_json={"source": ai_reply.get("source", ""), "mode": ai_reply.get("mode", "")},
    )
    db.add(user_msg)
    db.add(assistant_msg)
    conv.language = payload.language
    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return AgriBotChatOut(
        conversation_id=conv.id,
        user_message=AIMessageOut.model_validate(user_msg),
        assistant_message=AIMessageOut.model_validate(assistant_msg),
        source=ai_reply.get("source", "AgriBot"),
        mode=ai_reply.get("mode", "KNOWLEDGE_ENGINE"),
    )
