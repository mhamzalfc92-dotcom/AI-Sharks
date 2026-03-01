"""Workout logs router."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user, get_db_session, get_pagination_params
from app.core.exceptions import NotFoundException
from app.schemas.common import PaginatedResponse, PaginationParams
from app.schemas.workout_log import WorkoutLogCreate, WorkoutLogResponse, WorkoutLogUpdate
from app.services import workout_log_service

router = APIRouter()


@router.post("", response_model=WorkoutLogResponse, status_code=201)
def create_workout_log(
    data: WorkoutLogCreate,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Log a workout (exercise, weight, reps, sets)."""
    log = workout_log_service.create_workout_log(db, data, current_user)
    return WorkoutLogResponse.model_validate(log)


@router.get("", response_model=PaginatedResponse[WorkoutLogResponse])
def list_workout_logs(
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
    pagination: Annotated[PaginationParams, Depends(get_pagination_params)],
):
    """List your workout logs."""
    return workout_log_service.list_workout_logs(db, current_user, pagination)


@router.patch("/{log_id}", response_model=WorkoutLogResponse)
def update_workout_log(
    log_id: int,
    data: WorkoutLogUpdate,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Update workout log."""
    try:
        log = workout_log_service.update_workout_log(db, log_id, data, current_user)
        return WorkoutLogResponse.model_validate(log)
    except NotFoundException:
        raise


@router.delete("/{log_id}", status_code=204)
def delete_workout_log(
    log_id: int,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Delete workout log."""
    workout_log_service.delete_workout_log(db, log_id, current_user)
