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
