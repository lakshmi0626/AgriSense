from io import BytesIO
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

from .disease_detector import detect_plant_disease
from .models import (
    ChatRequest,
    DiseaseDetectionResponse,
    ImageAnalysisResponse,
    RecommendationRequest,
)
from .services import SUGGESTED_QUESTIONS, answer_question, recommend

app = FastAPI(
    title="AgriSense AI Service",
    version="2.0.0",
    description="OpenCV + PyTorch plant disease detection and bilingual AgriBot conversational AI",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
def health():
    return {"status": "UP", "service": "AgriSense AI Service", "mode": "pytorch-vision-and-agribot"}


@app.get("/suggested-questions")
def suggested_questions(language: str = "en"):
    lang = "te" if language == "te" else "en"
    return {"language": lang, "questions": SUGGESTED_QUESTIONS[lang]}


@app.post("/chat")
def chat(request: ChatRequest):
    return answer_question(
        message=request.message,
        language=request.language,
        history=[h.model_dump() for h in request.history],
        diagnosis_context=request.diagnosis_context,
    )


@app.post("/recommendations")
def crop_recommendations(request: RecommendationRequest):
    return recommend(request.model_dump())


async def _validate_upload(file: UploadFile) -> bytes:
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "An image file is required")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(413, "Image must be 5 MB or smaller")
    try:
        image = Image.open(BytesIO(content))
        image.verify()
    except Exception as exc:
        raise HTTPException(400, "Uploaded file is not a valid image") from exc
    return content


@app.post("/disease-detect", response_model=DiseaseDetectionResponse)
async def disease_detect(
    file: UploadFile = File(...),
    crop_type: str = Form("Tomato"),
    language: str = Form("en"),
):
    content = await _validate_upload(file)
    try:
        return detect_plant_disease(content, crop_type=crop_type, language=language)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/image-analysis", response_model=ImageAnalysisResponse)
async def image_analysis(
    file: UploadFile = File(...),
    crop_type: str = Form("Tomato"),
    language: str = Form("en"),
):
    """Compatibility alias returning the top prediction from the plant disease model."""
    content = await _validate_upload(file)
    try:
        result = detect_plant_disease(content, crop_type=crop_type, language=language)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return ImageAnalysisResponse(
        status=result.status,
        label=result.predicted_disease,
        confidence=result.confidence,
        disclaimer=result.disclaimer,
    )
