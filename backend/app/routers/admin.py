"""
LeafDoc – Admin Router
Admin-only endpoints for managing users, diseases, crops, and reports.
All endpoints require role=admin.
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.db.session import get_db
from app.db.models import User, Crop, Disease, Prediction, UserRole
from app.schemas.schemas import (
    UserResponse, CropCreate, CropResponse,
    DiseaseCreate, DiseaseInfo, MessageResponse
)
from app.routers.auth import get_admin_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/admin", tags=["👨‍💼 Admin"])


# ── GET /stats ────────────────────────────────────────────────────────────────
@router.get("/stats", summary="Get dashboard statistics")
async def get_stats(
    db:           AsyncSession = Depends(get_db),
    admin:        User         = Depends(get_admin_user),
):
    """Return overview stats for the admin dashboard."""

    total_users       = (await db.execute(select(func.count(User.id)))).scalar()
    active_users      = (await db.execute(
        select(func.count(User.id)).where(User.is_active == True)
    )).scalar()
    total_predictions = (await db.execute(select(func.count(Prediction.id)))).scalar()
    total_diseases    = (await db.execute(select(func.count(Disease.id)))).scalar()
    total_crops       = (await db.execute(select(func.count(Crop.id)))).scalar()

    # Top 5 most predicted diseases
    top_diseases_q = (
        select(Disease.name, func.count(Prediction.id).label("count"))
        .join(Prediction, Prediction.disease_id == Disease.id)
        .group_by(Disease.id)
        .order_by(desc("count"))
        .limit(5)
    )
    top_diseases_res = (await db.execute(top_diseases_q)).all()
    top_diseases     = [{"name": r[0], "count": r[1]} for r in top_diseases_res]

    # Feedback breakdown
    feedback_q = (
        select(Prediction.feedback, func.count(Prediction.id).label("count"))
        .where(Prediction.feedback.isnot(None))
        .group_by(Prediction.feedback)
    )
    feedback_res = (await db.execute(feedback_q)).all()
    feedback     = {r[0]: r[1] for r in feedback_res}

    return {
        "users"            : {"total": total_users, "active": active_users},
        "predictions"      : {"total": total_predictions},
        "diseases"         : {"total": total_diseases},
        "crops"            : {"total": total_crops},
        "top_diseases"     : top_diseases,
        "feedback_summary" : feedback,
    }


# ══════════════════════════════════════════════════════════════════
#  USER MANAGEMENT
# ══════════════════════════════════════════════════════════════════
@router.get("/users", response_model=List[UserResponse],
            summary="List all users")
async def list_users(
    page:      int  = Query(1,  ge=1),
    per_page:  int  = Query(20, ge=1, le=100),
    is_active: Optional[bool] = None,
    db:        AsyncSession   = Depends(get_db),
    admin:     User           = Depends(get_admin_user),
):
    """List all registered users with pagination and optional active filter."""
    stmt = select(User).order_by(desc(User.created_at))
    if is_active is not None:
        stmt = stmt.where(User.is_active == is_active)

    offset = (page - 1) * per_page
    stmt   = stmt.offset(offset).limit(per_page)

    result = await db.execute(stmt)
    users  = result.scalars().all()
    return [UserResponse.model_validate(u) for u in users]


@router.patch("/users/{user_id}/activate", response_model=MessageResponse,
              summary="Activate a user account")
async def activate_user(
    user_id: int,
    db:      AsyncSession = Depends(get_db),
    admin:   User         = Depends(get_admin_user),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user   = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = True
    await db.flush()
    return MessageResponse(message=f"User {user.username} activated successfully.")


@router.patch("/users/{user_id}/deactivate", response_model=MessageResponse,
              summary="Deactivate a user account")
async def deactivate_user(
    user_id: int,
    db:      AsyncSession = Depends(get_db),
    admin:   User         = Depends(get_admin_user),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user   = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role == UserRole.ADMIN:
        raise HTTPException(status_code=400, detail="Cannot deactivate another admin.")

    user.is_active = False
    await db.flush()
    return MessageResponse(message=f"User {user.username} deactivated.")


@router.patch("/users/{user_id}/make-admin", response_model=MessageResponse,
              summary="Grant admin role to a user")
async def make_admin(
    user_id: int,
    db:      AsyncSession = Depends(get_db),
    admin:   User         = Depends(get_admin_user),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user   = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.role = UserRole.ADMIN
    await db.flush()
    return MessageResponse(message=f"{user.username} is now an admin.")


@router.delete("/users/{user_id}", response_model=MessageResponse,
               summary="Delete a user account")
async def delete_user(
    user_id: int,
    db:      AsyncSession = Depends(get_db),
    admin:   User         = Depends(get_admin_user),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="You cannot delete your own account.")

    result = await db.execute(select(User).where(User.id == user_id))
    user   = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    await db.delete(user)
    return MessageResponse(message=f"User {user.username} deleted permanently.")


# ══════════════════════════════════════════════════════════════════
#  CROP MANAGEMENT
# ══════════════════════════════════════════════════════════════════
@router.get("/crops", response_model=List[CropResponse],
            summary="List all crops")
async def list_crops(
    db:    AsyncSession = Depends(get_db),
    admin: User         = Depends(get_admin_user),
):
    result = await db.execute(select(Crop).order_by(Crop.name))
    crops  = result.scalars().all()
    return [CropResponse.model_validate(c) for c in crops]


@router.post("/crops", response_model=CropResponse,
             status_code=status.HTTP_201_CREATED,
             summary="Add a new crop")
async def create_crop(
    data:  CropCreate,
    db:    AsyncSession = Depends(get_db),
    admin: User         = Depends(get_admin_user),
):
    existing = await db.execute(select(Crop).where(Crop.name == data.name))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Crop already exists.")

    crop = Crop(**data.model_dump())
    db.add(crop)
    await db.flush()
    return CropResponse.model_validate(crop)


@router.delete("/crops/{crop_id}", response_model=MessageResponse,
               summary="Delete a crop")
async def delete_crop(
    crop_id: int,
    db:      AsyncSession = Depends(get_db),
    admin:   User         = Depends(get_admin_user),
):
    result = await db.execute(select(Crop).where(Crop.id == crop_id))
    crop   = result.scalar_one_or_none()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    await db.delete(crop)
    return MessageResponse(message=f"Crop '{crop.name}' deleted.")


# ══════════════════════════════════════════════════════════════════
#  DISEASE MANAGEMENT
# ══════════════════════════════════════════════════════════════════
@router.post("/diseases", response_model=DiseaseInfo,
             status_code=status.HTTP_201_CREATED,
             summary="Add a new disease record")
async def create_disease(
    data:  DiseaseCreate,
    db:    AsyncSession = Depends(get_db),
    admin: User         = Depends(get_admin_user),
):
    # Verify crop exists
    crop_res = await db.execute(select(Crop).where(Crop.id == data.crop_id))
    crop     = crop_res.scalar_one_or_none()
    if not crop:
        raise HTTPException(status_code=404, detail=f"Crop id={data.crop_id} not found")

    # Check label uniqueness
    dup = await db.execute(select(Disease).where(Disease.class_label == data.class_label))
    if dup.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Class label already exists.")

    disease = Disease(**data.model_dump())
    db.add(disease)
    await db.flush()

    logger.info(f"✅ Disease added: {disease.class_label}")
    return DiseaseInfo(
        id=disease.id, name=disease.name, class_label=disease.class_label,
        crop_name=crop.name, description=disease.description,
        cause=disease.cause, symptoms=disease.symptoms,
        treatment=disease.treatment, pesticide=disease.pesticide,
        prevention=disease.prevention, severity_level=disease.severity_level,
        is_healthy=disease.is_healthy,
    )


@router.put("/diseases/{disease_id}", response_model=DiseaseInfo,
            summary="Update a disease record")
async def update_disease(
    disease_id: int,
    data:       DiseaseCreate,
    db:         AsyncSession = Depends(get_db),
    admin:      User         = Depends(get_admin_user),
):
    result  = await db.execute(select(Disease).where(Disease.id == disease_id))
    disease = result.scalar_one_or_none()
    if not disease:
        raise HTTPException(status_code=404, detail="Disease not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(disease, field, value)
    await db.flush()

    return DiseaseInfo(
        id=disease.id, name=disease.name, class_label=disease.class_label,
        crop_name=disease.crop.name if disease.crop else None,
        description=disease.description, cause=disease.cause,
        symptoms=disease.symptoms, treatment=disease.treatment,
        pesticide=disease.pesticide, prevention=disease.prevention,
        severity_level=disease.severity_level, is_healthy=disease.is_healthy,
    )


@router.delete("/diseases/{disease_id}", response_model=MessageResponse,
               summary="Delete a disease record")
async def delete_disease(
    disease_id: int,
    db:         AsyncSession = Depends(get_db),
    admin:      User         = Depends(get_admin_user),
):
    result  = await db.execute(select(Disease).where(Disease.id == disease_id))
    disease = result.scalar_one_or_none()
    if not disease:
        raise HTTPException(status_code=404, detail="Disease not found")
    await db.delete(disease)
    return MessageResponse(message=f"Disease '{disease.name}' deleted.")


# ══════════════════════════════════════════════════════════════════
#  PREDICTION LOGS
# ══════════════════════════════════════════════════════════════════
@router.get("/predictions", summary="View all prediction logs")
async def list_predictions(
    page:      int            = Query(1,   ge=1),
    per_page:  int            = Query(20,  ge=1, le=100),
    user_id:   Optional[int]  = None,
    db:        AsyncSession   = Depends(get_db),
    admin:     User           = Depends(get_admin_user),
):
    """View all user predictions with optional user filter. Paginated."""
    stmt = (
        select(Prediction)
        .order_by(desc(Prediction.predicted_at))
        .offset((page - 1) * per_page)
        .limit(per_page)
    )
    if user_id:
        stmt = stmt.where(Prediction.user_id == user_id)

    result      = await db.execute(stmt)
    predictions = result.scalars().all()

    return [
        {
            "id"              : p.id,
            "user_id"         : p.user_id,
            "disease_label"   : p.disease.class_label if p.disease else None,
            "confidence"      : round(p.confidence_score * 100, 2),
            "feedback"        : p.feedback,
            "processing_time" : p.processing_time,
            "predicted_at"    : p.predicted_at,
        }
        for p in predictions
    ]
