"""Attendance service."""

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.attendance import Attendance
from app.models.user import RoleEnum, User
from app.schemas.attendance import AttendanceCreate, AttendanceResponse, AttendanceUpdate
from app.schemas.common import PaginationParams, PaginatedResponse


def check_member_access(current_user: User, target_user_id: int) -> bool:
    """Check if current user can access target user's attendance."""
    if current_user.role.name == RoleEnum.ADMIN.value:
        return True
    if current_user.role.name == RoleEnum.TRAINER.value:
        target = current_user.members
        return any(m.id == target_user_id for m in target)
    if current_user.role.name == RoleEnum.MEMBER.value:
        return current_user.id == target_user_id
    return False


def create_attendance(
    db: Session,
    data: AttendanceCreate,
    current_user: User,
    is_member_self: bool = False,
) -> Attendance:
    """Create attendance record."""
    if is_member_self:
        # Member self check-in
        user_id = current_user.id
        check_in = data.check_in_time or datetime.now(timezone.utc)
        marked_by = None
    else:
        # Trainer/Admin marking attendance
        user_id = data.user_id
        check_in = data.check_in_time or datetime.now(timezone.utc)
        if not check_member_access(current_user, user_id):
            raise ForbiddenException("Cannot mark attendance for this member")
        marked_by = current_user.id if current_user.role.name != RoleEnum.ADMIN.value else None

    attendance = Attendance(
        user_id=user_id,
        check_in_time=check_in,
        check_out_time=data.check_out_time,
        notes=data.notes,
        marked_by_id=marked_by,
    )
    db.add(attendance)
    db.commit()
    db.refresh(attendance)
    return attendance


def update_attendance(
    db: Session,
    attendance_id: int,
    data: AttendanceUpdate,
    current_user: User,
) -> Attendance:
    """Update attendance (e.g. check-out)."""
    attendance = db.get(Attendance, attendance_id)
    if not attendance:
        raise NotFoundException("Attendance not found")

    if not check_member_access(current_user, attendance.user_id):
        raise ForbiddenException("Cannot update this attendance")

    if data.check_out_time is not None:
        attendance.check_out_time = data.check_out_time
    if data.notes is not None:
        attendance.notes = data.notes

    db.commit()
    db.refresh(attendance)
    return attendance


def get_attendance_by_id(db: Session, attendance_id: int) -> Optional[Attendance]:
    """Get attendance by ID."""
    return db.get(Attendance, attendance_id)


def list_attendance(
    db: Session,
    user_id: Optional[int],
    start_date: Optional[datetime],
    end_date: Optional[datetime],
    pagination: PaginationParams,
    current_user: User,
) -> PaginatedResponse[AttendanceResponse]:
    """List attendance with filters."""
    query = select(Attendance)

    if user_id:
        if not check_member_access(current_user, user_id):
            raise ForbiddenException("Cannot view this user's attendance")
        query = query.where(Attendance.user_id == user_id)
    else:
        # Admin sees all; trainer sees their members; member sees only self
        if current_user.role.name == RoleEnum.MEMBER.value:
            query = query.where(Attendance.user_id == current_user.id)
        elif current_user.role.name == RoleEnum.TRAINER.value:
            member_ids = [m.id for m in current_user.members]
            if member_ids:
                query = query.where(Attendance.user_id.in_(member_ids))
            else:
                query = query.where(Attendance.user_id == -1)  # No members

    if start_date:
        query = query.where(Attendance.check_in_time >= start_date)
    if end_date:
        query = query.where(Attendance.check_in_time <= end_date)

    count_query = select(func.count()).select_from(query.subquery())
    total = db.execute(count_query).scalar() or 0

    query = (
        query.order_by(Attendance.check_in_time.desc())
        .offset(pagination.offset)
        .limit(pagination.page_size)
    )
    result = db.execute(query).scalars().all()

    return PaginatedResponse.create(
        items=[AttendanceResponse.model_validate(a) for a in result],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


def get_monthly_summary(
    db: Session,
    month: int,
    year: int,
    user_id: Optional[int],
    current_user: User,
) -> dict:
    """Get monthly attendance summary."""
    query = select(Attendance).where(
        func.extract("month", Attendance.check_in_time) == month,
        func.extract("year", Attendance.check_in_time) == year,
    )

    if user_id:
        if not check_member_access(current_user, user_id):
            raise ForbiddenException("Cannot view this user's attendance")
        query = query.where(Attendance.user_id == user_id)
    else:
        if current_user.role.name == RoleEnum.MEMBER.value:
            query = query.where(Attendance.user_id == current_user.id)
        elif current_user.role.name == RoleEnum.TRAINER.value:
            member_ids = [m.id for m in current_user.members]
            if member_ids:
                query = query.where(Attendance.user_id.in_(member_ids))
            else:
                return {"total_visits": 0, "month": month, "year": year}

    count = db.execute(select(func.count()).select_from(query.subquery())).scalar() or 0
    return {"total_visits": count, "month": month, "year": year, "user_id": user_id}


def get_total_visits(
    db: Session,
    user_id: int,
    current_user: User,
) -> int:
    """Get total visit count for a user."""
    if not check_member_access(current_user, user_id):
        raise ForbiddenException("Cannot view this user's attendance")

    return db.execute(
        select(func.count()).where(Attendance.user_id == user_id)
    ).scalar() or 0
