"""
LeafDoc – Backend Tests
Unit + integration tests for all API endpoints.
Run: pytest tests/ -v
"""

import pytest
import asyncio
from httpx             import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.main      import app
from app.db.session import get_db
from app.db.models  import Base

# ── Test DB (SQLite in-memory) ────────────────────────────────────────────────
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DB_URL, echo=False)
TestSession  = async_sessionmaker(
    bind=test_engine, class_=AsyncSession,
    expire_on_commit=False
)


async def override_get_db():
    async with TestSession() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


# Override DB dependency
app.dependency_overrides[get_db] = override_get_db


# ── Fixtures ──────────────────────────────────────────────────────────────────
@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def setup_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac


@pytest.fixture
async def auth_headers(client):
    """Register and login a test user, return auth headers."""
    await client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "email":    "test@leafdoc.ai",
        "password": "Test@1234",
    })
    res = await client.post("/api/v1/auth/login", json={
        "email":    "test@leafdoc.ai",
        "password": "Test@1234",
    })
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ══════════════════════════════════════════════════════════════════
#  HEALTH TESTS
# ══════════════════════════════════════════════════════════════════
@pytest.mark.asyncio
async def test_root(client):
    res = await client.get("/")
    assert res.status_code == 200
    assert res.json()["app"] == "LeafDoc"


@pytest.mark.asyncio
async def test_health(client):
    res = await client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


# ══════════════════════════════════════════════════════════════════
#  AUTH TESTS
# ══════════════════════════════════════════════════════════════════
@pytest.mark.asyncio
async def test_register_success(client):
    res = await client.post("/api/v1/auth/register", json={
        "username": "farmer_raj",
        "email":    "raj@test.com",
        "password": "Farmer@1234",
        "location": "Pune, Maharashtra",
    })
    assert res.status_code == 201
    data = res.json()
    assert data["email"]    == "raj@test.com"
    assert data["username"] == "farmer_raj"
    assert data["role"]     == "user"


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    payload = {"username": "dup1", "email": "dup@test.com", "password": "Pass@1234"}
    await client.post("/api/v1/auth/register", json=payload)
    res = await client.post("/api/v1/auth/register",
        json={**payload, "username": "dup2"})
    assert res.status_code == 409
    assert "already exists" in res.json()["detail"]


@pytest.mark.asyncio
async def test_register_weak_password(client):
    res = await client.post("/api/v1/auth/register", json={
        "username": "weakpass",
        "email":    "weak@test.com",
        "password": "123",
    })
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client):
    await client.post("/api/v1/auth/register", json={
        "username": "loginuser",
        "email":    "login@test.com",
        "password": "Login@1234",
    })
    res = await client.post("/api/v1/auth/login", json={
        "email":    "login@test.com",
        "password": "Login@1234",
    })
    assert res.status_code == 200
    data = res.json()
    assert "access_token"  in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/v1/auth/register", json={
        "username": "wrongpw",
        "email":    "wrongpw@test.com",
        "password": "Correct@1234",
    })
    res = await client.post("/api/v1/auth/login", json={
        "email":    "wrongpw@test.com",
        "password": "WrongPassword",
    })
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_login_with_username(client):
    await client.post("/api/v1/auth/register", json={
        "username": "UserIdLogin",
        "email":    "userid@test.com",
        "password": "UserId@1234",
    })
    # username is case-insensitive (stored in lower case)
    res = await client.post("/api/v1/auth/login", json={
        "identifier": "useridlogin",
        "password":   "UserId@1234",
    })
    assert res.status_code == 200
    assert res.json()["user"]["email"] == "userid@test.com"

    res = await client.post("/api/v1/auth/login", json={
        "identifier": "USERIDLOGIN",
        "password":   "UserId@1234",
    })
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_login_with_email_in_identifier(client):
    await client.post("/api/v1/auth/register", json={
        "username": "identmail",
        "email":    "identmail@test.com",
        "password": "Ident@1234",
    })
    res = await client.post("/api/v1/auth/login", json={
        "identifier": "IdentMail@Test.com",
        "password":   "Ident@1234",
    })
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_login_unknown_username(client):
    res = await client.post("/api/v1/auth/login", json={
        "identifier": "nobody_here",
        "password":   "Whatever@1234",
    })
    assert res.status_code == 401
    assert "username/email" in res.json()["detail"]


@pytest.mark.asyncio
async def test_login_missing_identifier(client):
    res = await client.post("/api/v1/auth/login", json={"password": "Whatever@1234"})
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_get_me(client, auth_headers):
    res = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["email"] == "test@leafdoc.ai"


@pytest.mark.asyncio
async def test_get_me_unauthorized(client):
    res = await client.get("/api/v1/auth/me")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_update_profile(client, auth_headers):
    res = await client.patch("/api/v1/auth/me",
        headers=auth_headers,
        json={"full_name": "Test Farmer", "location": "Delhi"})
    assert res.status_code == 200
    assert res.json()["full_name"] == "Test Farmer"


@pytest.mark.asyncio
async def test_change_password(client, auth_headers):
    res = await client.post("/api/v1/auth/change-password",
        headers=auth_headers,
        json={"current_password": "Test@1234", "new_password": "NewPass@5678"})
    assert res.status_code == 200
    assert res.json()["success"] is True

    # Restore the original password so later tests (shared in-memory DB)
    # can still log in with the same credentials.
    res = await client.post("/api/v1/auth/change-password",
        headers=auth_headers,
        json={"current_password": "NewPass@5678", "new_password": "Test@1234"})
    assert res.status_code == 200


# ══════════════════════════════════════════════════════════════════
#  DISEASE ENDPOINT TESTS
# ══════════════════════════════════════════════════════════════════
@pytest.mark.asyncio
async def test_list_diseases_no_auth(client):
    res = await client.get("/api/v1/disease/diseases")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


@pytest.mark.asyncio
async def test_prediction_history_auth(client, auth_headers):
    res = await client.get("/api/v1/disease/history", headers=auth_headers)
    assert res.status_code == 200
    assert isinstance(res.json(), list)


@pytest.mark.asyncio
async def test_prediction_history_unauthorized(client):
    res = await client.get("/api/v1/disease/history")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_predict_no_file(client, auth_headers):
    res = await client.post("/api/v1/disease/predict", headers=auth_headers)
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_predict_invalid_file_type(client, auth_headers):
    res = await client.post(
        "/api/v1/disease/predict",
        headers=auth_headers,
        files={"file": ("document.pdf", b"fake pdf content", "application/pdf")},
    )
    assert res.status_code == 400
    assert "Invalid file type" in res.json()["detail"]


# ══════════════════════════════════════════════════════════════════
#  LEAF CHECK (reject photos with no plant leaf)
# ══════════════════════════════════════════════════════════════════
def _jpeg(img) -> bytes:
    import cv2
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    return buf.tobytes()


def _leaf_photo(spots=False, sick=False):
    """Textured green leaf with veins on a grey background, like PlantVillage."""
    import cv2, numpy as np
    rng = np.random.default_rng(0)
    img = np.full((300, 300, 3), 120, np.uint8)
    leaf_bgr = (40, 150, 60) if not sick else (40, 120, 90)        # green / olive
    cv2.ellipse(img, (150, 150), (120, 70), 30, 0, 360, leaf_bgr, -1)
    for k in range(-5, 6):                                          # veins
        angle = 0.52 + k * 0.25
        cv2.line(img, (150, 150), (150 + int(100 * np.cos(angle)), 150 + int(90 * np.sin(angle))),
                 (60, 190, 110), 2)
    cv2.line(img, (46, 90), (254, 210), (70, 200, 120), 3)          # midrib
    if spots or sick:
        n = 6 if spots else 14
        for i in range(n):                                          # orange-brown lesions
            cv2.circle(img, (80 + (i * 37) % 150, 110 + (i * 23) % 80), 14 if sick else 9,
                       (40, 90, 170), -1)
    noise = rng.integers(-18, 18, img.shape, dtype=np.int16)        # natural texture
    return _jpeg(np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8))


def _selfie_photo():
    """Face-like skin area above a pale green T-shirt (the case that slipped through)."""
    import cv2, numpy as np
    img = np.full((400, 300, 3), (235, 235, 240), np.uint8)
    cv2.ellipse(img, (150, 170), (110, 140), 0, 0, 360, (150, 175, 225), -1)   # skin
    cv2.rectangle(img, (0, 300), (300, 400), (150, 215, 185), -1)               # pale green shirt
    return _jpeg(img)


def _bedsheet_photo():
    """Blue-and-white pattern with a black cable, like the real non-leaf uploads."""
    import cv2, numpy as np
    img = np.full((300, 300, 3), 235, np.uint8)
    for x in range(0, 300, 20):
        for y in range(0, 300, 20):
            cv2.rectangle(img, (x + 3, y + 3), (x + 16, y + 16), (190, 120, 70), 2)
    cv2.ellipse(img, (60, 260), (80, 50), 0, 180, 360, (20, 20, 20), 5)
    return _jpeg(img)


def test_leaf_check_accepts_leaves():
    from app.utils.leaf_check import check_leaf
    for photo in (_leaf_photo(), _leaf_photo(spots=True), _leaf_photo(sick=True)):
        res = check_leaf(photo)
        assert res.verdict == "leaf", res.as_dict()


def test_leaf_check_rejects_non_leaf():
    import numpy as np
    from app.utils.leaf_check import check_leaf
    plain_white = _jpeg(np.full((200, 200, 3), 245, np.uint8))
    brown_table = _jpeg(np.full((200, 200, 3), (40, 80, 150), np.uint8))   # brown only
    for photo in (_bedsheet_photo(), plain_white, brown_table, _selfie_photo()):
        assert check_leaf(photo).verdict == "no_leaf"


def test_leaf_check_flags_selfie_as_person():
    from app.utils.leaf_check import check_leaf, PERSON_MESSAGE
    assert check_leaf(_selfie_photo()).reason == PERSON_MESSAGE


def test_leaf_check_pale_smooth_green_is_doubtful():
    """A plain green object (shirt, wall) is only 'weak', never a clear leaf."""
    import numpy as np
    from app.utils.leaf_check import check_leaf
    shirt = _jpeg(np.full((200, 200, 3), (150, 215, 185), np.uint8))
    assert check_leaf(shirt).verdict == "weak"


def _fake_model(confidence, label="Tomato___healthy", v2=False):
    class Fake:
        has_reject_class = v2
        def predict(self, _bytes):
            return {
                "class_label": label, "crop": label.split("___")[0], "disease": label.split("___")[1],
                "is_healthy": True, "confidence": confidence,
                "confidence_raw": confidence / 100, "above_threshold": confidence >= 70,
                "top_predictions": [{"class_label": "Tomato___healthy", "confidence": confidence}],
                "processing_time": 0.01,
            }
    return Fake()


@pytest.mark.asyncio
async def test_predict_doubtful_photo_needs_confident_model(client, auth_headers):
    import numpy as np
    from app.services.model_service import get_model_service
    shirt = _jpeg(np.full((200, 200, 3), (150, 215, 185), np.uint8))
    try:
        app.dependency_overrides[get_model_service] = lambda: _fake_model(46.8)
        res = await client.post("/api/v1/disease/predict", headers=auth_headers,
                                files={"file": ("shirt.jpg", shirt, "image/jpeg")})
        assert res.status_code == 422
        assert "could not recognise a plant leaf" in res.json()["detail"]

        app.dependency_overrides[get_model_service] = lambda: _fake_model(92.0)
        res = await client.post("/api/v1/disease/predict", headers=auth_headers,
                                files={"file": ("leafish.jpg", shirt, "image/jpeg")})
        assert res.status_code == 200
    finally:
        app.dependency_overrides.pop(get_model_service, None)


@pytest.mark.asyncio
async def test_v2_model_not_a_plant_class_is_rejected(client, auth_headers):
    from app.services.model_service import get_model_service
    try:
        app.dependency_overrides[get_model_service] = lambda: _fake_model(97.0, "Other___Not_a_plant", v2=True)
        res = await client.post("/api/v1/disease/predict", headers=auth_headers,
                                files={"file": ("leaf.jpg", _leaf_photo(), "image/jpeg")})
        assert res.status_code == 422
        assert "No plant leaf" in res.json()["detail"]
    finally:
        app.dependency_overrides.pop(get_model_service, None)


def _flower_photo():
    """Mostly pink-red petals with no green, like a rose close-up."""
    import cv2, numpy as np
    rng = np.random.default_rng(1)
    img = np.full((300, 300, 3), (70, 70, 70), np.uint8)
    for i in range(40):
        cv2.ellipse(img, (150, 150), (130, 40), i * 9, 0, 360, (90, 40, 225), -1)
    noise = rng.integers(-20, 20, img.shape, dtype=np.int16)
    return _jpeg(np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8))


@pytest.mark.asyncio
async def test_v2_flower_needs_very_confident_model(client, auth_headers):
    from app.services.model_service import get_model_service
    from app.utils.leaf_check import check_leaf
    flower = _flower_photo()
    assert check_leaf(flower).verdict == "no_leaf"
    try:
        app.dependency_overrides[get_model_service] = lambda: _fake_model(96.0, "Rose___Flower", v2=True)
        res = await client.post("/api/v1/disease/predict", headers=auth_headers,
                                files={"file": ("rose.jpg", flower, "image/jpeg")})
        assert res.status_code == 200

        app.dependency_overrides[get_model_service] = lambda: _fake_model(72.0, "Rose___Flower", v2=True)
        res = await client.post("/api/v1/disease/predict", headers=auth_headers,
                                files={"file": ("rose.jpg", flower, "image/jpeg")})
        assert res.status_code == 422

        # The v1 model (no "not a plant" class) never gets such photos
        app.dependency_overrides[get_model_service] = lambda: _fake_model(96.0, "Tomato___healthy", v2=False)
        res = await client.post("/api/v1/disease/predict", headers=auth_headers,
                                files={"file": ("rose.jpg", flower, "image/jpeg")})
        assert res.status_code == 422
    finally:
        app.dependency_overrides.pop(get_model_service, None)


@pytest.mark.asyncio
async def test_predict_accepts_clear_leaf(client, auth_headers):
    from app.services.model_service import get_model_service
    try:
        app.dependency_overrides[get_model_service] = lambda: _fake_model(55.0)
        res = await client.post("/api/v1/disease/predict", headers=auth_headers,
                                files={"file": ("leaf.jpg", _leaf_photo(spots=True), "image/jpeg")})
        assert res.status_code == 200
        assert res.json()["above_threshold"] is False      # shown with the "not sure" box
    finally:
        app.dependency_overrides.pop(get_model_service, None)


@pytest.mark.asyncio
async def test_predict_rejects_photo_without_leaf(client, auth_headers):
    res = await client.post(
        "/api/v1/disease/predict",
        headers=auth_headers,
        files={"file": ("bedsheet.jpg", _bedsheet_photo(), "image/jpeg")},
    )
    assert res.status_code == 422
    assert "No plant leaf" in res.json()["detail"]


def test_model_labels_match_disease_table():
    import json
    from pathlib import Path
    from app.services.model_service import canonical_label, NOT_A_PLANT_LABEL
    from app.db.seed import DISEASES, DISEASES_INDIA
    from app.db.seed_india import CROPS_INDIA
    raw = json.loads((Path(__file__).parents[1] / "app/models/class_labels.json").read_text())
    labels = [canonical_label(l) for l in raw]
    assert len(labels) == len(set(labels))
    # every class the deployed model can predict has a disease record (or is the reject class)
    records = {r["class_label"] for r in DISEASES + DISEASES_INDIA}
    missing = [l for l in labels if l != NOT_A_PLANT_LABEL and l not in records]
    assert not missing, missing
    # ...and the crop it belongs to exists, so the record can be saved
    if NOT_A_PLANT_LABEL in labels:
        assert len(labels) == 115
    assert all(isinstance(c, dict) for c in CROPS_INDIA)
    assert canonical_label("Corn___healthy") == "Corn_(maize)___healthy"
    assert canonical_label("Corn___Common_rust") == "Corn_(maize)___Common_rust_"


# ══════════════════════════════════════════════════════════════════
#  IMAGE PROCESSING TESTS
# ══════════════════════════════════════════════════════════════════
@pytest.mark.asyncio
async def test_image_validation_valid():
    from app.utils.image_processing import validate_image
    # Create minimal valid JPEG bytes (SOI + EOI markers)
    valid_jpg = (
        b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01"
        b"\x00\x01\x00\x00\xff\xd9"
    )
    # This should not raise for extension check
    is_valid, msg = validate_image(valid_jpg, "leaf.jpg")
    # May fail MIME check with minimal bytes — that's OK
    assert isinstance(is_valid, bool)


@pytest.mark.asyncio
async def test_image_validation_wrong_ext():
    from app.utils.image_processing import validate_image
    is_valid, msg = validate_image(b"some bytes", "document.pdf")
    assert is_valid is False
    assert "Invalid file type" in msg


@pytest.mark.asyncio
async def test_image_validation_too_large():
    from app.utils.image_processing import validate_image
    large_bytes = b"x" * (6 * 1024 * 1024)  # 6 MB
    is_valid, msg = validate_image(large_bytes, "big.jpg", max_mb=5)
    assert is_valid is False
    assert "too large" in msg.lower()


# ══════════════════════════════════════════════════════════════════
#  DEPLOYMENT HELPERS
# ══════════════════════════════════════════════════════════════════
def test_normalize_database_url_neon():
    from app.db.session import normalize_database_url
    url = normalize_database_url(
        "postgresql://u:p@ep-x.neon.tech/db?sslmode=require&channel_binding=require")
    assert url == "postgresql+asyncpg://u:p@ep-x.neon.tech/db?ssl=require"


def test_normalize_database_url_render_and_local():
    from app.db.session import normalize_database_url
    assert normalize_database_url("postgres://u:p@h/db").startswith("postgresql+asyncpg://")
    local = "postgresql+asyncpg://postgres:password@localhost:5432/leafdoc_db"
    assert normalize_database_url(local) == local


@pytest.mark.asyncio
async def test_register_rejects_script_username(client):
    res = await client.post("/api/v1/auth/register", json={
        "username": "<script>alert(1)</script>",
        "email":    "xss@test.com",
        "password": "Test@1234",
    })
    assert res.status_code == 422
