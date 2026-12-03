from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.db.seed import seed_initial_data
from app.db.session import SessionLocal
from app.routers import admin, agribot, auth, consultations, crops, diagnoses, health, notifications, weather

SUPPORTED_CROPS = [
    {"key": "Rice", "name_en": "Rice (Paddy)", "name_te": "వరి", "seasons": ["Kharif", "Rabi"]},
    {"key": "Tomato", "name_en": "Tomato", "name_te": "టమాటా", "seasons": ["Kharif", "Rabi", "Summer"]},
    {"key": "Cotton", "name_en": "Cotton", "name_te": "పత్తి", "seasons": ["Kharif"]},
    {"key": "Chilli", "name_en": "Chilli", "name_te": "మిరప", "seasons": ["Kharif", "Rabi"]},
    {"key": "Maize", "name_en": "Maize", "name_te": "మొక్కజొన్న", "seasons": ["Kharif", "Rabi"]},
    {"key": "Groundnut", "name_en": "Groundnut", "name_te": "వేరుశెనగ", "seasons": ["Kharif", "Rabi"]},
    {"key": "Mango", "name_en": "Mango", "name_te": "మామిడి", "seasons": ["Perennial"]},
    {"key": "Banana", "name_en": "Banana", "name_te": "అరటి", "seasons": ["Perennial"]},
]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    db = SessionLocal()
    try:
        try:
            seed_initial_data(db)
        except Exception:
            db.rollback()
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="AgriSense mobile-first AI agriculture platform REST API",
        lifespan=lifespan,
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    prefix = settings.API_V1_PREFIX

    @app.get(f"{prefix}/crops/catalog", tags=["Crops"])
    def crop_catalog():
        return SUPPORTED_CROPS

    app.include_router(health.router, prefix=prefix)
    app.include_router(auth.router, prefix=prefix)
    app.include_router(crops.router, prefix=prefix)
    app.include_router(diagnoses.router, prefix=prefix)
    app.include_router(weather.router, prefix=prefix)
    app.include_router(agribot.router, prefix=prefix)
    app.include_router(notifications.router, prefix=prefix)
    app.include_router(consultations.router, prefix=prefix)
    app.include_router(admin.router, prefix=prefix)

    return app


app = create_app()
