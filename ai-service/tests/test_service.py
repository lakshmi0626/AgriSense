from io import BytesIO

import cv2
from fastapi.testclient import TestClient
import numpy as np
from PIL import Image

from app.main import app

client = TestClient(app)


def _make_leaf_image_bytes(width: int = 256, height: int = 256) -> bytes:
    """Generate a synthetic textured green leaf image for OpenCV + PyTorch pipeline tests."""
    img = np.zeros((height, width, 3), dtype=np.uint8)
    # Green background leaf surface
    img[:, :] = (45, 130, 50)  # BGR
    # Add leaf vein texture so Laplacian blur check passes cleanly
    cv2.line(img, (width // 2, 10), (width // 2, height - 10), (70, 175, 80), 4)
    for y in range(30, height - 20, 28):
        cv2.line(img, (width // 2, y), (30, y - 15), (65, 165, 75), 2)
        cv2.line(img, (width // 2, y), (width - 30, y - 15), (65, 165, 75), 2)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    return buf.tobytes()


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "UP"


def test_chat_telugu_and_english():
    en = client.post("/chat", json={"message": "What fertilizer is suitable for tomato?", "language": "en"})
    assert en.status_code == 200
    assert "tomato" in en.json()["answer"].lower()
    assert en.json()["mode"] in {"KNOWLEDGE_ENGINE", "OPENAI_LLM"}

    te = client.post(
        "/chat",
        json={"message": "నా వరి పంట ఆకులు పసుపు రంగులోకి మారుతున్నాయి.", "language": "te"},
    )
    assert te.status_code == 200
    assert "వరి" in te.json()["answer"]


def test_suggested_questions():
    res_te = client.get("/suggested-questions?language=te")
    assert res_te.status_code == 200
    assert len(res_te.json()["questions"]) >= 4


def test_invalid_chat_rejected():
    assert client.post("/chat", json={"message": "x", "language": "en"}).status_code == 422


def test_disease_detect_real_model_and_validation():
    # Reject non-image upload
    bad = client.post(
        "/disease-detect",
        files={"file": ("note.txt", b"not an image", "text/plain")},
        data={"crop_type": "Tomato", "language": "en"},
    )
    assert bad.status_code == 400

    # Reject tiny image (< 64x64)
    tiny = Image.new("RGB", (32, 32), color=(40, 140, 40))
    tiny_buf = BytesIO()
    tiny.save(tiny_buf, format="PNG")
    too_small = client.post(
        "/disease-detect",
        files={"file": ("tiny.png", tiny_buf.getvalue(), "image/png")},
        data={"crop_type": "Tomato", "language": "en"},
    )
    assert too_small.status_code == 400

    # Real OpenCV preprocessing + PyTorch pretrained MobileNetV2 classification
    leaf_bytes = _make_leaf_image_bytes()
    res = client.post(
        "/disease-detect",
        files={"file": ("leaf.jpg", leaf_bytes, "image/jpeg")},
        data={"crop_type": "Tomato", "language": "en"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["crop_type"] == "Tomato"
    assert 0.0 <= body["confidence"] <= 1.0
    assert len(body["top_predictions"]) >= 1
    assert body["image_quality"]["width"] == 256
    assert body["symptoms"]
    assert body["preventive_measures"]
    assert body["treatment_guidance"]
