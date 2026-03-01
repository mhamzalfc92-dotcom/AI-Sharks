"""Workout tip service."""

from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.user import RoleEnum, User
from app.models.workout_tip import WorkoutTip
from app.schemas.common import PaginationParams, PaginatedResponse
from app.schemas.workout_tip import WorkoutTipCreate, WorkoutTipResponse, WorkoutTipUpdate


def _can_view_tip(tip: WorkoutTip, user: User) -> bool:
    """Check if user can view tip based on visibility."""
    if tip.visibility == "all":
        return True
    if tip.visibility == "trainer_specific" and user.role.name == RoleEnum.MEMBER.value:
        return user.trainer_id == tip.created_by
    return True


def _visibility_filter(query, current_user: User):
    """Add visibility filter for members."""
    if current_user.role.name in (RoleEnum.ADMIN.value, RoleEnum.TRAINER.value):
        return query
    return query.where(
        or_(
            WorkoutTip.visibility == "all",
            (
                (WorkoutTip.visibility == "trainer_specific")
                & (WorkoutTip.created_by == (current_user.trainer_id or -1))
            ),
        )
    )


def create_workout_tip(
    db: Session,
    data: WorkoutTipCreate,
    current_user: User,
) -> WorkoutTip:
    """Create workout tip (trainer/admin only)."""
    if current_user.role.name not in (RoleEnum.ADMIN.value, RoleEnum.TRAINER.value):
        raise ForbiddenException("Only trainers and admins can create workout tips")

    tip = WorkoutTip(
        title=data.title,
        content=data.content,
        category=data.category.value,
        visibility=data.visibility.value,
        created_by=current_user.id,
    )
    db.add(tip)
    db.commit()
    db.refresh(tip)
    return tip


def get_workout_tip(db: Session, tip_id: int, current_user: User) -> Optional[WorkoutTip]:
    """Get workout tip by ID."""
    tip = db.get(WorkoutTip, tip_id)
    if not tip:
        return None
    if not _can_view_tip(tip, current_user):
        return None
    return tip


def update_workout_tip(
    db: Session,
    tip_id: int,
    data: WorkoutTipUpdate,
    current_user: User,
) -> WorkoutTip:
    """Update workout tip."""
    tip = db.get(WorkoutTip, tip_id)
    if not tip:
        raise NotFoundException("Workout tip not found")

    if tip.created_by != current_user.id and current_user.role.name != RoleEnum.ADMIN.value:
        raise ForbiddenException("Can only edit your own tips")

    if data.title is not None:
        tip.title = data.title
    if data.content is not None:
        tip.content = data.content
    if data.category is not None:
        tip.category = data.category.value
    if data.visibility is not None:
        tip.visibility = data.visibility.value

    db.commit()
    db.refresh(tip)
    return tip


def delete_workout_tip(db: Session, tip_id: int, current_user: User) -> None:
    """Delete workout tip."""
    tip = db.get(WorkoutTip, tip_id)
    if not tip:
        raise NotFoundException("Workout tip not found")

    if tip.created_by != current_user.id and current_user.role.name != RoleEnum.ADMIN.value:
        raise ForbiddenException("Can only delete your own tips")

    db.delete(tip)
    db.commit()


def list_workout_tips(
    db: Session,
    category_filter: Optional[str],
    pagination: PaginationParams,
    current_user: User,
) -> PaginatedResponse[WorkoutTipResponse]:
    """List workout tips with optional category filter."""
    query = select(WorkoutTip)

    if category_filter:
        query = query.where(WorkoutTip.category == category_filter)

    query = _visibility_filter(query, current_user)

    count_query = select(func.count()).select_from(query.subquery())
    total = db.execute(count_query).scalar() or 0

    query = (
        query.order_by(WorkoutTip.created_at.desc())
        .offset(pagination.offset)
        .limit(pagination.page_size)
    )
    result = list(db.execute(query).scalars().all())

    return PaginatedResponse.create(
        items=[WorkoutTipResponse.model_validate(t) for t in result],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )
