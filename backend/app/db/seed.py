from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.models import FarmingTip, User

DEFAULT_FARMING_TIPS = [
    {
        "title_en": "Inspect Rice Leaves Early Morning for Blast",
        "title_te": "వరి ఆకులను ఉదయం పూట బ్లాస్ట్ తెగులు కోసం పరిశీలించండి",
        "content_en": (
            "Check rice leaves for diamond-shaped grey-centered spots, especially after humid nights. "
            "Avoid excess nitrogen top-dressing and ensure proper drainage."
        ),
        "content_te": (
            "తేమ ఎక్కువగా ఉన్న రాత్రుల తర్వాత వరి ఆకులపై బూడిద రంగు మధ్యభాగంతో డైమండ్ ఆకారపు మచ్చలు ఉన్నాయో పరిశీలించండి. "
            "అధిక నత్రజని ఎరువులు వాడకండి మరియు నీటి పారుదల సక్రమంగా ఉండేలా చూడండి."
        ),
        "crop_type": "Rice",
        "season": "Kharif",
        "category": "Disease Prevention",
    },
    {
        "title_en": "Mulching & Drip Moisture Check for Tomato",
        "title_te": "టమాటా పంటలో మల్చింగ్ మరియు నేల తేమ పరిశీలన",
        "content_en": (
            "Organic mulching around tomato plants reduces soil splash onto lower leaves, helping prevent "
            "Early Blight and Bacterial Spot. Water at the root zone in the morning."
        ),
        "content_te": (
            "టమాటా మొక్కల చుట్టూ సేంద్రియ మల్చింగ్ వేయడం వల్ల నేల మట్టి కింది ఆకులపై పడకుండా ఎర్లీ బ్లైట్ మరియు బాక్టీరియల్ మచ్చ తెగుళ్లను తగ్గిస్తుంది. "
            "ఉదయం వేళల్లో వేరుభాగంలో నీరు పెట్టండి."
        ),
        "crop_type": "Tomato",
        "season": "Rabi",
        "category": "Crop Care",
    },
    {
        "title_en": "Balanced Soil Nutrition Before Sowing Cotton & Chilli",
        "title_te": "పత్తి, మిరప విత్తే ముందు సమతుల్య నేల పోషకాలు",
        "content_en": (
            "Test soil pH and NPK before basal fertilizer application. Healthy root nutrition improves "
            "natural tolerance against sucking pests and leaf spot diseases."
        ),
        "content_te": (
            "విత్తనం వేసే ముందు నేల pH మరియు NPK పరీక్ష చేయించండి. సమతుల్య పోషకాలు పంటకు చీడపీడలు, ఆకుమచ్చ తెగుళ్లపై సహజ నిరోధకతను పెంచుతాయి."
        ),
        "crop_type": "Cotton",
        "season": "Kharif",
        "category": "Soil Health",
    },
]


def seed_initial_data(db: Session) -> None:
    """Seed initial farming tips and optional env-configured admin account."""
    existing_tip = db.execute(select(FarmingTip.id).limit(1)).scalar_one_or_none()
    if existing_tip is None:
        for tip in DEFAULT_FARMING_TIPS:
            db.add(FarmingTip(**tip, is_published=True))

    settings = get_settings()
    if settings.ADMIN_BOOTSTRAP_EMAIL and settings.ADMIN_BOOTSTRAP_PASSWORD:
        admin_email = settings.ADMIN_BOOTSTRAP_EMAIL.strip().lower()
        existing_admin = db.execute(select(User).where(User.email == admin_email)).scalar_one_or_none()
        if existing_admin is None:
            db.add(
                User(
                    full_name=settings.ADMIN_BOOTSTRAP_NAME,
                    email=admin_email,
                    password_hash=hash_password(settings.ADMIN_BOOTSTRAP_PASSWORD),
                    role="admin",
                    preferred_language="en",
                    is_active=True,
                )
            )

    db.commit()
