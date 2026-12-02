import json, uuid, logging
import aiofiles
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timezone

from app.db.session import get_db
from app.db.models import Prediction, Disease, User
from app.schemas.schemas import (
    PredictionResponse, PredictionFeedback,
    PredictionHistory, DiseaseInfo, MessageResponse, TopPrediction
)
from app.services.model_service import get_model_service, ModelService
from app.routers.auth import get_current_user
from app.config import settings
from app.utils.leaf_check import check_leaf, NO_LEAF_MESSAGE, PERSON_MESSAGE
from app.services.model_service import NOT_A_PLANT_LABEL

STRICT_CONFIDENCE = 0.85    # needed when the photo shows little leaf colour

logger    = logging.getLogger(__name__)
router    = APIRouter(prefix="/api/v1/disease", tags=["🌿 Disease Detection"])
UPLOAD_DIR = Path(settings.UPLOAD_DIR)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/predict", response_model=PredictionResponse)
async def predict_disease(
    file:          UploadFile        = File(...),
    db:            AsyncSession      = Depends(get_db),
    current_user:  User              = Depends(get_current_user),
    model_service: ModelService      = Depends(get_model_service),
):
    ext = Path(file.filename).suffix.lstrip(".").lower()
    if ext not in settings.allowed_extensions_list:
        raise HTTPException(400, f"Invalid file type. Allowed: {', '.join(settings.allowed_extensions_list)}")

    image_bytes = await file.read()
    if len(image_bytes) > settings.max_file_size_bytes:
        raise HTTPException(413, f"File too large. Max: {settings.MAX_FILE_SIZE_MB}MB")

    # The model only knows leaves and would "diagnose" any photo, so check
    # for a plant leaf first and don't save or score photos without one.
    leaf = None
    if settings.LEAF_CHECK_ENABLED:
        try:
            leaf = check_leaf(image_bytes)
        except Exception:
            raise HTTPException(400, "File does not appear to be a valid image.")
        # A person is always rejected. A photo with little green is rejected
        # too, unless the model has a "not a plant" class (v2): flowers can be
        # mostly red/yellow, so then the model gets to decide (strictly, below).
        if leaf.verdict == "no_leaf" and (leaf.reason == PERSON_MESSAGE
                                          or not model_service.has_reject_class):
            logger.info(f"Rejected non-leaf upload from user {current_user.id}: {leaf.as_dict()}")
            raise HTTPException(422, leaf.reason)

    try:
        result = model_service.predict(image_bytes)
    except RuntimeError as e:
        raise HTTPException(503, f"Model not available: {e}")
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(500, "Error processing image. Try a clearer photo.")

    # The v2 model itself can say "this is not a plant".
    if result["class_label"] == NOT_A_PLANT_LABEL:
        logger.info(f"Model rejected upload from user {current_user.id} as not a plant "
                    f"({result['confidence']}%)")
        raise HTTPException(422, NO_LEAF_MESSAGE)

    # Little leaf colour (e.g. a flower photo): accept only a very confident plant result.
    if leaf is not None and leaf.verdict == "no_leaf" and result["confidence_raw"] < STRICT_CONFIDENCE:
        logger.info(f"Rejected colourful non-leaf upload from user {current_user.id}: "
                    f"{leaf.as_dict()} conf={result['confidence']}")
        raise HTTPException(422, NO_LEAF_MESSAGE)

    # A doubtful leaf (pale or smooth green, e.g. a green shirt) is only
    # accepted when the model itself is confident about it.
    if leaf is not None and leaf.verdict == "weak" and not result["above_threshold"]:
        logger.info(f"Rejected doubtful upload from user {current_user.id}: "
                    f"{leaf.as_dict()} conf={result['confidence']}")
        raise HTTPException(422, leaf.reason)

    filename  = f"{uuid.uuid4().hex}.{ext}"
    file_path = UPLOAD_DIR / filename
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(image_bytes)

    stmt = select(Disease).where(Disease.class_label == result["class_label"])
    disease_record = (await db.execute(stmt)).scalar_one_or_none()

    disease_info = None
    if disease_record:
        disease_info = DiseaseInfo(
            id=disease_record.id, name=disease_record.name,
            class_label=disease_record.class_label,
            crop_name=disease_record.crop.name if disease_record.crop else None,
            description=disease_record.description, cause=disease_record.cause,
            symptoms=disease_record.symptoms, treatment=disease_record.treatment,
            pesticide=disease_record.pesticide, prevention=disease_record.prevention,
            severity_level=disease_record.severity_level, is_healthy=disease_record.is_healthy,
        )

    pred = Prediction(
        user_id=current_user.id,
        disease_id=disease_record.id if disease_record else None,
        image_path=str(file_path), image_filename=filename,
        confidence_score=result["confidence_raw"],
        top_predictions=json.dumps(result["top_predictions"]),
        processing_time=result["processing_time"],
        predicted_at=datetime.now(timezone.utc),
    )
    db.add(pred)
    await db.flush()

    return PredictionResponse(
        id=pred.id, class_label=result["class_label"],
        crop=result["crop"], disease=result["disease"],
        is_healthy=result["is_healthy"], confidence=result["confidence"],
        above_threshold=result["above_threshold"],
        top_predictions=[TopPrediction(**p) for p in result["top_predictions"]],
        processing_time=result["processing_time"],
        disease_info=disease_info,
        image_url=f"/uploads/{filename}",
        predicted_at=pred.predicted_at,
    )


@router.get("/history", response_model=List[PredictionHistory])
async def get_history(
    page:         int         = Query(1, ge=1),
    per_page:     int         = Query(10, ge=1, le=50),
    db:           AsyncSession = Depends(get_db),
    current_user: User         = Depends(get_current_user),
):
    stmt = (
        select(Prediction)
        .where(Prediction.user_id == current_user.id)
        .order_by(desc(Prediction.predicted_at))
        .offset((page - 1) * per_page).limit(per_page)
    )
    predictions = (await db.execute(stmt)).scalars().all()
    return [
        PredictionHistory(
            id=p.id,
            class_label=p.disease.class_label if p.disease else None,
            confidence=round(p.confidence_score * 100, 2),
            feedback=p.feedback,
            image_url=f"/uploads/{p.image_filename}",
            predicted_at=p.predicted_at,
        ) for p in predictions
    ]


@router.post("/feedback/{prediction_id}", response_model=MessageResponse)
async def submit_feedback(
    prediction_id: int,
    data:          PredictionFeedback,
    db:            AsyncSession = Depends(get_db),
    current_user:  User         = Depends(get_current_user),
):
    stmt = select(Prediction).where(
        Prediction.id == prediction_id,
        Prediction.user_id == current_user.id
    )
    pred = (await db.execute(stmt)).scalar_one_or_none()
    if not pred:
        raise HTTPException(404, "Prediction not found")
    pred.feedback = data.feedback
    pred.notes    = data.notes
    await db.flush()
    return MessageResponse(message="Feedback submitted. Thank you!")


@router.get("/diseases", response_model=List[DiseaseInfo])
async def list_diseases(
    is_healthy: Optional[bool] = None,
    db:         AsyncSession   = Depends(get_db),
):
    stmt = select(Disease)
    if is_healthy is not None:
        stmt = stmt.where(Disease.is_healthy == is_healthy)
    diseases = (await db.execute(stmt)).scalars().all()
    return [
        DiseaseInfo(
            id=d.id, name=d.name, class_label=d.class_label,
            crop_name=d.crop.name if d.crop else None,
            description=d.description, cause=d.cause,
            symptoms=d.symptoms, treatment=d.treatment,
            pesticide=d.pesticide, prevention=d.prevention,
            severity_level=d.severity_level, is_healthy=d.is_healthy,
        ) for d in diseases
    ]


@router.get("/diseases/{class_label}", response_model=DiseaseInfo)
async def get_disease(class_label: str, db: AsyncSession = Depends(get_db)):
    stmt    = select(Disease).where(Disease.class_label == class_label)
    disease = (await db.execute(stmt)).scalar_one_or_none()
    if not disease:
        raise HTTPException(404, "Disease not found")
    return DiseaseInfo(
        id=disease.id, name=disease.name, class_label=disease.class_label,
        crop_name=disease.crop.name if disease.crop else None,
        description=disease.description, cause=disease.cause,
        symptoms=disease.symptoms, treatment=disease.treatment,
        pesticide=disease.pesticide, prevention=disease.prevention,
        severity_level=disease.severity_level, is_healthy=disease.is_healthy,
    )
