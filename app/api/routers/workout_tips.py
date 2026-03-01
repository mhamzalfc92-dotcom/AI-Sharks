"""Workout tips router."""

from typing import Annotated, Any, Optional

from fastapi import APIRouter, Depends, Query

from app.api.deps import RequireTrainer, get_current_user, get_db_session, get_pagination_params
from app.core.exceptions import NotFoundException
from app.models.workout_tip import WorkoutCategoryEnum
from app.schemas.common import PaginatedResponse, PaginationParams
from app.schemas.workout_tip import WorkoutTipCreate, WorkoutTipResponse, WorkoutTipUpdate
from app.services import workout_tip_service

router = APIRouter()


@router.post("", response_model=WorkoutTipResponse, status_code=201)
def create_workout_tip(
    data: WorkoutTipCreate,
    current_user: Annotated[Any, RequireTrainer],
    db: Annotated[object, Depends(get_db_session)],
):
    """Create workout tip (trainer/admin only)."""
    tip = workout_tip_service.create_workout_tip(db, data, current_user)
    return _tip_to_response(tip)


@router.get("", response_model=PaginatedResponse[WorkoutTipResponse])
def list_workout_tips(
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
    pagination: Annotated[PaginationParams, Depends(get_pagination_params)],
    category: Optional[WorkoutCategoryEnum] = Query(None),
):
    """List workout tips with optional category filter."""
    category_str = category.value if category else None
    return workout_tip_service.list_workout_tips(
        db, category_str, pagination, current_user
    )


@router.get("/{tip_id}", response_model=WorkoutTipResponse)
def get_workout_tip(
    tip_id: int,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Get workout tip by ID."""
    tip = workout_tip_service.get_workout_tip(db, tip_id, current_user)
    if not tip:
        raise NotFoundException("Workout tip not found")
    return _tip_to_response(tip)


@router.patch("/{tip_id}", response_model=WorkoutTipResponse)
def update_workout_tip(
    tip_id: int,
    data: WorkoutTipUpdate,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Update workout tip (creator or admin)."""
    tip = workout_tip_service.update_workout_tip(db, tip_id, data, current_user)
    return _tip_to_response(tip)


@router.delete("/{tip_id}", status_code=204)
def delete_workout_tip(
    tip_id: int,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Delete workout tip (creator or admin)."""
    workout_tip_service.delete_workout_tip(db, tip_id, current_user)


def _tip_to_response(tip) -> WorkoutTipResponse:
    return WorkoutTipResponse(
        id=tip.id,
        title=tip.title,
        content=tip.content,
        category=tip.category,
        visibility=tip.visibility,
        created_by=tip.created_by,
        created_at=tip.created_at,
    )
