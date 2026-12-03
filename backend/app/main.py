"""
LeafDoc – FastAPI Application Entry Point
Plant Disease Detection System | MCSP-232
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.config import settings
from app.db.session import init_db
from app.services.model_service import get_model_service
from app.routers import auth, disease, admin

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── STARTUP ──────────────────────────────────────────────────
    logger.info("🌿 LeafDoc starting up ...")

    # Create DB tables
    await init_db()
    logger.info("✅ Database ready")

    # First-run data (crops, diseases, admin user). Safe to repeat: existing rows are skipped.
    try:
        from app.db.seed import seed_database
        await seed_database()
    except Exception as exc:  # never block startup because of seeding
        logger.error(f"Seeding failed: {exc}")

    # Load ML model
    model_service = get_model_service()
    if model_service.model_loaded:
        logger.info("✅ ML model loaded")
    else:
        logger.warning("⚠️  ML model not loaded — place leafdoc_model.tflite (or .h5) in app/models/ and set MODEL_PATH")

    # Create upload directory
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    logger.info(f"✅ Upload directory ready: {settings.UPLOAD_DIR}")

    logger.info(f"🚀 LeafDoc v{settings.APP_VERSION} running in {settings.APP_ENV} mode")

    yield  # App is running

    # ── SHUTDOWN ──────────────────────────────────────────────────
    logger.info("🌿 LeafDoc shutting down ...")


# ── App instance ──────────────────────────────────────────────────────────────
app = FastAPI(
    title          = f"🌿 {settings.APP_NAME} API",
    description    = """
**LeafDoc – AI Plant Disease Detection System**

Upload a leaf photograph and get instant disease diagnosis powered by
MobileNetV2 deep learning model (v2) trained on 89,000+ images: PlantVillage
plus Indian crops, herbs and flowers.

### Features
- 🔍 115 classes across 49 crops, herbs and flowers, plus a "not a plant" check
- 💊 Get treatment & remedy recommendations
- 📊 View prediction history & confidence scores
- 🔐 Secure JWT authentication
- 👨‍💼 Admin dashboard for system management
    """,
    version        = settings.APP_VERSION,
    docs_url       = "/docs",
    redoc_url      = "/redoc",
    openapi_url    = "/openapi.json",
    lifespan       = lifespan,
)


# ── Middleware ────────────────────────────────────────────────────────────────
# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins     = settings.allowed_origins_list,
    allow_credentials = True,
    allow_methods     = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers     = ["*"],
)

# GZip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)


# ── Static files (uploaded images) ───────────────────────────────────────────
app.mount(
    "/uploads",
    StaticFiles(directory=settings.UPLOAD_DIR),
    name="uploads",
)


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(disease.router)
app.include_router(admin.router)


# ── Root endpoint ─────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"], summary="API root")
async def root():
    return {
        "app"     : settings.APP_NAME,
        "version" : settings.APP_VERSION,
        "status"  : "running",
        "docs"    : "/docs",
        "message" : "🌿 Welcome to LeafDoc – AI Plant Doctor!",
    }


@app.get("/health", tags=["Health"], summary="Health check")
async def health_check():
    model_service = get_model_service()
    return JSONResponse({
        "status"       : "healthy",
        "app"          : settings.APP_NAME,
        "version"      : settings.APP_VERSION,
        "environment"  : settings.APP_ENV,
        "model_loaded" : model_service.model_loaded,
        "database"     : "connected",
    })
