from io import BytesIO

from PIL import Image
from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.models import CropDiagnosis, User
from app.db.seed import seed_initial_data
from app.routers import agribot as agribot_router
from app.routers import diagnoses as diagnoses_router
from app.routers import weather as weather_router


def _register_and_get_token(client, email: str, role: str = "farmer", **extra) -> dict:
    payload = {
        "full_name": extra.pop("full_name", f"{role.title()} User"),
        "email": email,
        "password": "Password1234",
        "role": role,
        "preferred_language": "en",
        **extra,
    }
    res = client.post("/api/v1/auth/register", json=payload)
    assert res.status_code == 201, res.text
    return res.json()


def _make_png_bytes() -> bytes:
    img = Image.new("RGB", (160, 160), color=(45, 135, 55))
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_crops_crud_and_detail(client):
    farmer = _register_and_get_token(client, "cropfarmer@example.com")
    headers = {"Authorization": f"Bearer {farmer['access_token']}"}

    created = client.post(
        "/api/v1/crops",
        headers=headers,
        json={
            "crop_name": "Rice",
            "variety": "BPT 5204 (Samba Mahsuri)",
            "sowing_date": "2026-07-10",
            "land_area_acres": 3.5,
            "soil_type": "Alluvial Clay",
            "location": "Tenali, Guntur",
        },
    )
    assert created.status_code == 201
    crop_id = created.json()["id"]

    listed = client.get("/api/v1/crops", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["variety"] == "BPT 5204 (Samba Mahsuri)"

    detail = client.get(f"/api/v1/crops/{crop_id}", headers=headers)
    assert detail.status_code == 200
    assert "guidance" in detail.json()
    assert "en" in detail.json()["guidance"]
    assert "te" in detail.json()["guidance"]

    updated = client.put(
        f"/api/v1/crops/{crop_id}",
        headers=headers,
        json={"land_area_acres": 4.0, "soil_type": "Black Cotton"},
    )
    assert updated.status_code == 200
    assert updated.json()["land_area_acres"] == 4.0

    deleted = client.delete(f"/api/v1/crops/{crop_id}", headers=headers)
    assert deleted.status_code == 204
    assert client.get("/api/v1/crops", headers=headers).json() == []


def test_crop_doctor_upload_diagnosis_and_agribot_followup(client, db_session, monkeypatch, tmp_path):
    get_settings().UPLOAD_DIR = str(tmp_path / "uploads")

    async def fake_ai_detect(content, filename, content_type, crop_type, language):
        return {
            "status": "PREDICTED",
            "crop_type": crop_type,
            "predicted_disease": "Tomato Early Blight",
            "predicted_disease_te": "టమాటా ఎర్లీ బ్లైట్",
            "confidence": 0.912,
            "is_uncertain": False,
            "severity": "moderate",
            "symptoms": ["Dark concentric rings on lower leaves"],
            "symptoms_te": ["కింది ఆకులపై వృత్తాకార మచ్చలు"],
            "possible_causes": ["Alternaria solani"],
            "possible_causes_te": ["శిలీంధ్రం"],
            "preventive_measures": ["Apply organic mulch"],
            "preventive_measures_te": ["మల్చింగ్ వేయండి"],
            "treatment_guidance": ["Remove infected leaves and consult officer"],
            "treatment_guidance_te": ["వ్యాధి సోకిన ఆకులను తొలగించండి"],
            "model_name": "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification",
            "top_predictions": [{"label": "Tomato Early blight", "confidence": 0.912}],
        }

    async def fake_ai_chat(message, language, history, diagnosis_context):
        assert diagnosis_context is not None
        assert diagnosis_context["predicted_disease"] == "Tomato Early Blight"
        return {
            "answer": "Remove affected lower leaves and water at the roots in the morning.",
            "source": "AgriBot Test Engine",
            "mode": "KNOWLEDGE_ENGINE",
        }

    monkeypatch.setattr(diagnoses_router, "call_ai_disease_detector", fake_ai_detect)
    monkeypatch.setattr(agribot_router, "call_ai_chat", fake_ai_chat)

    farmer = _register_and_get_token(client, "diagfarmer@example.com")
    headers = {"Authorization": f"Bearer {farmer['access_token']}"}

    crop_res = client.post(
        "/api/v1/crops",
        headers=headers,
        json={"crop_name": "Tomato", "land_area_acres": 2.0},
    )
    crop_id = crop_res.json()["id"]

    # Invalid file type rejected
    bad = client.post(
        "/api/v1/diagnoses/analyze",
        headers=headers,
        files={"file": ("bad.txt", b"hello", "text/plain")},
        data={"crop_type": "Tomato"},
    )
    assert bad.status_code == 400

    # Valid leaf image analyzed & persisted
    res = client.post(
        "/api/v1/diagnoses/analyze",
        headers=headers,
        files={"file": ("tomato_leaf.png", _make_png_bytes(), "image/png")},
        data={"crop_type": "Tomato", "crop_id": crop_id, "language": "en"},
    )
    assert res.status_code == 201, res.text
    diag = res.json()
    assert diag["predicted_disease"] == "Tomato Early Blight"
    assert diag["confidence"] == 0.912
    assert diag["crop_id"] == crop_id

    # Uploaded image can be retrieved securely with auth
    img_get = client.get(diag["image_url"], headers=headers)
    assert img_get.status_code == 200
    assert img_get.headers["content-type"] == "image/png"
    assert client.get(diag["image_url"]).status_code == 401

    # AgriBot follow-up linked to diagnosis
    chat = client.post(
        "/api/v1/agribot/chat",
        headers=headers,
        json={
            "message": "How do I treat this disease safely?",
            "language": "en",
            "crop_diagnosis_id": diag["id"],
            "voice_used": True,
        },
    )
    assert chat.status_code == 200
    conv_id = chat.json()["conversation_id"]
    msgs = client.get(f"/api/v1/agribot/conversations/{conv_id}/messages", headers=headers)
    assert msgs.status_code == 200
    assert len(msgs.json()) == 2
    assert msgs.json()[0]["voice_used"] is True


def test_weather_and_notifications_and_tips(client, db_session, monkeypatch):
    seed_initial_data(db_session)

    async def fake_geocode(location):
        return 16.3067, 80.4365, "Guntur, Andhra Pradesh, India"

    async def fake_meteo(lat, lon):
        return {
            "current": {
                "temperature_2m": 31.4,
                "relative_humidity_2m": 68,
                "rain": 0.0,
                "weather_code": 2,
                "wind_speed_10m": 11.5,
            },
            "daily": {
                "time": ["2026-12-03", "2026-12-04"],
                "weather_code": [2, 61],
                "temperature_2m_max": [32.0, 29.5],
                "temperature_2m_min": [22.0, 21.5],
                "precipitation_sum": [0.0, 8.4],
                "precipitation_probability_max": [10, 75],
            },
        }

    monkeypatch.setattr(weather_router, "geocode_location", fake_geocode)
    monkeypatch.setattr(weather_router, "fetch_open_meteo", fake_meteo)

    farmer = _register_and_get_token(client, "weatherfarmer@example.com")
    headers = {"Authorization": f"Bearer {farmer['access_token']}"}

    w = client.get("/api/v1/weather?location=Guntur", headers=headers)
    assert w.status_code == 200
    assert w.json()["temperature_c"] == 31.4
    assert len(w.json()["forecast"]) == 2

    notifs = client.get("/api/v1/notifications", headers=headers)
    assert notifs.status_code == 200
    assert len(notifs.json()) >= 1
    nid = notifs.json()[0]["id"]
    assert client.patch(f"/api/v1/notifications/{nid}/read", headers=headers).json()["is_read"] is True

    tips = client.get("/api/v1/farming-tips")
    assert tips.status_code == 200
    assert len(tips.json()) >= 3


def test_expert_verification_consultations_websocket_and_admin_dashboard(client, db_session):
    farmer = _register_and_get_token(client, "f1@example.com", full_name="Farmer Raju")
    expert = _register_and_get_token(
        client,
        "e1@example.com",
        role="expert",
        full_name="Dr. Lakshmi",
        specialization="Rice & Tomato Pathology",
        qualification="Ph.D.",
        experience_years=10,
        license_number="LIC-101",
    )
    admin = User(
        full_name="Admin User",
        email="sysadmin@example.com",
        password_hash=hash_password("AdminPass1234"),
        role="admin",
        preferred_language="en",
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()

    admin_token = client.post(
        "/api/v1/auth/login",
        json={"identifier": "sysadmin@example.com", "password": "AdminPass1234"},
    ).json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    farmer_headers = {"Authorization": f"Bearer {farmer['access_token']}"}
    expert_headers = {"Authorization": f"Bearer {expert['access_token']}"}

    # Unverified expert must NOT appear in verified experts directory
    assert client.get("/api/v1/experts").json() == []

    # Admin sees pending verification and approves expert
    verifications = client.get("/api/v1/admin/expert-verifications", headers=admin_headers).json()
    assert len(verifications) == 1
    ver_id = verifications[0]["id"]
    decision = client.post(
        f"/api/v1/admin/expert-verifications/{ver_id}/decision",
        headers=admin_headers,
        json={"decision": "approved", "notes": "Credentials verified"},
    )
    assert decision.status_code == 200
    assert decision.json()["verified"] is True

    # Now expert appears in verified directory & filter works
    experts_list = client.get("/api/v1/experts?q=Lakshmi").json()
    assert len(experts_list) == 1
    expert_id = experts_list[0]["user_id"]

    # Farmer creates a video consultation request
    cons = client.post(
        "/api/v1/consultations",
        headers=farmer_headers,
        json={
            "expert_id": expert_id,
            "crop_type": "Rice",
            "topic": "Leaf spots spreading",
            "description": "Grey centered spots appeared after rain.",
            "call_type": "video",
        },
    )
    assert cons.status_code == 201
    cons_id = cons.json()["id"]
    assert cons.json()["call_room_id"]

    # Expert accepts consultation & exchanges chat message + WebSocket signaling
    accepted = client.patch(
        f"/api/v1/consultations/{cons_id}/status",
        headers=expert_headers,
        json={"status": "accepted"},
    )
    assert accepted.status_code == 200
    assert accepted.json()["status"] == "accepted"

    msg = client.post(
        f"/api/v1/consultations/{cons_id}/messages",
        headers=expert_headers,
        json={"content": "Please upload a closer leaf photo or join the video call."},
    )
    assert msg.status_code == 201

    with client.websocket_connect(
        f"/api/v1/ws/consultations/{cons_id}?token={farmer['access_token']}"
    ) as ws_farmer:
        with client.websocket_connect(
            f"/api/v1/ws/consultations/{cons_id}?token={expert['access_token']}"
        ) as ws_expert:
            join_notice = ws_farmer.receive_json()
            assert join_notice["type"] == "peer_joined"
            ws_farmer.send_json({"type": "webrtc_offer", "sdp": "dummy-sdp"})
            relayed = ws_expert.receive_json()
            assert relayed["type"] == "webrtc_offer"

    # Admin stats & farming tip CRUD
    stats = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert stats.status_code == 200
    assert stats.json()["farmers_count"] == 1
    assert stats.json()["verified_experts_count"] == 1
    assert stats.json()["consultations_count"] == 1

    tip = client.post(
        "/api/v1/admin/farming-tips",
        headers=admin_headers,
        json={
            "title_en": "Groundnut Gypsum Tip",
            "title_te": "వేరుశెనగలో జిప్సం వాడకం",
            "content_en": "Apply gypsum at pegging stage for better pod filling.",
            "content_te": "ఊడలు దిగే దశలో జిప్సం వేయండి.",
            "crop_type": "Groundnut",
            "season": "Kharif",
            "category": "Nutrition",
        },
    )
    assert tip.status_code == 201
    tip_id = tip.json()["id"]
    assert client.delete(f"/api/v1/admin/farming-tips/{tip_id}", headers=admin_headers).status_code == 204
