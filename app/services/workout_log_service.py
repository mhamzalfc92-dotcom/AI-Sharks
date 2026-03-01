"""Workout log service."""

from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.user import User
from app.models.workout_log import WorkoutLog
from app.schemas.common import PaginationParams, PaginatedResponse
from app.schemas.workout_log import WorkoutLogCreate, WorkoutLogResponse, WorkoutLogUpdate


def create_workout_log(db: Session, data: WorkoutLogCreate, user: User) -> WorkoutLog:
    """Create workout log entry."""
    log = WorkoutLog(
        user_id=user.id,
        exercise=data.exercise,
        weight_kg=data.weight_kg,
        reps=data.reps,
        sets=data.sets,
        notes=data.notes,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_workout_log(db: Session, log_id: int, user: User) -> Optional[WorkoutLog]:
    """Get workout log by ID (own only)."""
    log = db.get(WorkoutLog, log_id)
    if not log or log.user_id != user.id:
        return None
    return log


def update_workout_log(
    db: Session, log_id: int, data: WorkoutLogUpdate, user: User
) -> WorkoutLog:
    """Update workout log."""
    log = get_workout_log(db, log_id, user)
    if not log:
        raise NotFoundException("Workout log not found")

    if data.exercise is not None:
        log.exercise = data.exercise
    if data.weight_kg is not None:
        log.weight_kg = data.weight_kg
    if data.reps is not None:
        log.reps = data.reps
    if data.sets is not None:
        log.sets = data.sets
    if data.notes is not None:
        log.notes = data.notes

    db.commit()
    db.refresh(log)
    return log


def delete_workout_log(db: Session, log_id: int, user: User) -> None:
    """Delete workout log."""
    log = get_workout_log(db, log_id, user)
    if not log:
        raise NotFoundException("Workout log not found")
    db.delete(log)
    db.commit()


def list_workout_logs(
    db: Session,
    user: User,
    pagination: PaginationParams,
) -> PaginatedResponse[WorkoutLogResponse]:
    """List workout logs for current user."""
    query = select(WorkoutLog).where(WorkoutLog.user_id == user.id)

    count_query = select(func.count()).select_from(query.subquery())
    total = db.execute(count_query).scalar() or 0

    query = (
        query.order_by(WorkoutLog.created_at.desc())
        .offset(pagination.offset)
        .limit(pagination.page_size)
    )
    result = db.execute(query).scalars().all()

    return PaginatedResponse.create(
        items=[WorkoutLogResponse.model_validate(r) for r in result],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )
