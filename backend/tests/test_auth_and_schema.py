from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi import Depends
from sqlalchemy import create_engine, inspect, select

from app.core.security import hash_password, require_roles
from app.db.models import ExpertProfile, ExpertVerification, FarmerProfile, Notification, User


def test_alembic_migration_creates_all_14_tables(tmp_path):
    db_file = tmp_path / "alembic_check.db"
    db_url = f"sqlite:///{db_file}"
    backend_root = Path(__file__).resolve().parents[1]

    alembic_cfg = Config(str(backend_root / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_root / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", db_url)

    command.upgrade(alembic_cfg, "head")

    engine = create_engine(db_url)
    tables = set(inspect(engine).get_table_names())
    engine.dispose()

    expected_tables = {
        "users",
        "farmer_profiles",
        "expert_profiles",
        "expert_verifications",
        "crops",
        "crop_diagnoses",
        "uploaded_images",
        "ai_conversations",
        "ai_messages",
        "consultations",
        "consultation_messages",
        "notifications",
        "farming_tips",
        "weather_records",
    }
    assert expected_tables.issubset(tables)


def test_health_and_crop_catalog(client):
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["status"] == "UP"
    assert health.json()["database"] == "up"

    catalog = client.get("/api/v1/crops/catalog")
    assert catalog.status_code == 200
    crop_keys = {item["key"] for item in catalog.json()}
    assert crop_keys == {"Rice", "Tomato", "Cotton", "Chilli", "Maize", "Groundnut", "Mango", "Banana"}


def test_register_farmer_login_refresh_and_update_profile(client, db_session):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ramesh Kumar",
            "email": "ramesh@example.com",
            "phone": "9876543210",
            "password": "StrongPassword123",
            "role": "farmer",
            "preferred_language": "te",
            "village": "Tenali",
            "district": "Guntur",
            "state": "Andhra Pradesh",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["role"] == "farmer"
    assert data["user"]["preferred_language"] == "te"
    assert data["user"]["farmer_profile"]["district"] == "Guntur"
    assert data["access_token"]
    assert data["refresh_token"]

    # Welcome notification and farmer profile persisted
    notifs = db_session.execute(select(Notification)).scalars().all()
    assert len(notifs) == 1
    assert db_session.execute(select(FarmerProfile)).scalar_one().village == "Tenali"

    # Duplicate email rejected
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ramesh Duplicate",
            "email": "ramesh@example.com",
            "password": "StrongPassword123",
            "role": "farmer",
        },
    )
    assert dup.status_code == 409

    # Login via phone works
    login = client.post(
        "/api/v1/auth/login",
        json={"identifier": "9876543210", "password": "StrongPassword123"},
    )
    assert login.status_code == 200
    access = login.json()["access_token"]
    refresh = login.json()["refresh_token"]

    # Wrong password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"identifier": "ramesh@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # /me requires valid access token
    assert client.get("/api/v1/auth/me").status_code == 401
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"})
    assert me.status_code == 200
    assert me.json()["email"] == "ramesh@example.com"

    # Update profile
    updated = client.put(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access}"},
        json={"district": "Krishna", "preferred_crops": ["Rice", "Chilli"]},
    )
    assert updated.status_code == 200
    assert updated.json()["farmer_profile"]["district"] == "Krishna"
    assert updated.json()["farmer_profile"]["preferred_crops"] == ["Rice", "Chilli"]

    # Refresh token rejects access token and accepts refresh token
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": access}).status_code == 401
    refreshed = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert refreshed.status_code == 200
    assert refreshed.json()["access_token"]


def test_register_expert_creates_pending_verification_and_blocks_admin_signup(client, db_session):
    # Admin public registration must be rejected
    admin_attempt = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Fake Admin",
            "email": "fakeadmin@example.com",
            "password": "StrongPassword123",
            "role": "admin",
        },
    )
    assert admin_attempt.status_code == 422

    expert_reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Dr. Sita Devi",
            "email": "sita.expert@example.com",
            "password": "ExpertPassword123",
            "role": "expert",
            "preferred_language": "te",
            "specialization": "Rice & Chilli Pathology",
            "qualification": "Ph.D. Plant Pathology",
            "experience_years": 9,
            "license_number": "AP-AGRI-4412",
        },
    )
    assert expert_reg.status_code == 201
    body = expert_reg.json()
    assert body["user"]["role"] == "expert"
    assert body["user"]["expert_profile"]["verified"] is False

    profile = db_session.execute(select(ExpertProfile)).scalar_one()
    verification = db_session.execute(select(ExpertVerification)).scalar_one()
    assert profile.verified is False
    assert verification.status == "pending"
    assert verification.license_number == "AP-AGRI-4412"


def test_role_based_permission_dependency(client, db_session):
    app = client.app

    @app.get("/api/v1/_test/admin-only")
    def admin_only_route(_admin: User = Depends(require_roles("admin"))):
        return {"ok": True}

    farmer_res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Farmer One",
            "email": "farmer1@example.com",
            "password": "Password1234",
            "role": "farmer",
        },
    )
    farmer_token = farmer_res.json()["access_token"]
    assert (
        client.get("/api/v1/_test/admin-only", headers={"Authorization": f"Bearer {farmer_token}"}).status_code
        == 403
    )

    admin_user = User(
        full_name="System Admin",
        email="admin@example.com",
        password_hash=hash_password("AdminPass1234"),
        role="admin",
        preferred_language="en",
        is_active=True,
    )
    db_session.add(admin_user)
    db_session.commit()

    admin_login = client.post(
        "/api/v1/auth/login",
        json={"identifier": "admin@example.com", "password": "AdminPass1234"},
    )
    admin_token = admin_login.json()["access_token"]
    assert (
        client.get("/api/v1/_test/admin-only", headers={"Authorization": f"Bearer {admin_token}"}).status_code
        == 200
    )
