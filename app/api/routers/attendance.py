"""Attendance router."""

from datetime import datetime
from typing import Annotated, Any, Optional

from fastapi import APIRouter, Depends, Query

from app.api.deps import RequireAdmin, RequireTrainer, get_current_user, get_db_session, get_pagination_params
from app.core.exceptions import NotFoundException
from app.schemas.attendance import (
    AttendanceCreate,
    AttendanceMemberCheckIn,
    AttendanceResponse,
    AttendanceSummary,
    AttendanceUpdate,
)
from app.schemas.common import PaginatedResponse, PaginationParams
from app.services import attendance_service

router = APIRouter()


@router.post("", response_model=AttendanceResponse, status_code=201)
def create_attendance(
    data: AttendanceCreate,
    current_user: Annotated[Any, RequireTrainer],
    db: Annotated[object, Depends(get_db_session)],
):
    """Mark attendance for a member (trainer/admin only)."""
    attendance = attendance_service.create_attendance(db, data, current_user, is_member_self=False)
    return _attendance_to_response(attendance)


@router.post("/check-in", response_model=AttendanceResponse, status_code=201)
def member_check_in(
    data: AttendanceMemberCheckIn,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Member self check-in."""
    create_data = AttendanceCreate(
        user_id=current_user.id,
        check_in_time=None,
        check_out_time=None,
        notes=data.notes,
    )
    attendance = attendance_service.create_attendance(db, create_data, current_user, is_member_self=True)
    return _attendance_to_response(attendance)


@router.patch("/{attendance_id}", response_model=AttendanceResponse)
def update_attendance(
    attendance_id: int,
    data: AttendanceUpdate,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Update attendance (check-out, notes)."""
    attendance = attendance_service.update_attendance(db, attendance_id, data, current_user)
    return _attendance_to_response(attendance)


@router.get("", response_model=PaginatedResponse[AttendanceResponse])
def list_attendance(
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
    pagination: Annotated[PaginationParams, Depends(get_pagination_params)],
    user_id: Optional[int] = Query(None, description="Filter by user (admin/trainer)"),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    """List attendance with filters."""
    return attendance_service.list_attendance(
        db, user_id, start_date, end_date, pagination, current_user
    )


@router.get("/summary", response_model=AttendanceSummary)
def get_monthly_summary(
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    user_id: Optional[int] = Query(None, description="User ID (admin/trainer)"),
):
    """Get monthly attendance summary."""
    summary = attendance_service.get_monthly_summary(db, month, year, user_id, current_user)
    return AttendanceSummary(**summary)


@router.get("/{attendance_id}", response_model=AttendanceResponse)
def get_attendance(
    attendance_id: int,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Get attendance by ID."""
    attendance = attendance_service.get_attendance_by_id(db, attendance_id)
    if not attendance:
        raise NotFoundException("Attendance not found")
    # Access check - user must own or have access
    if current_user.role.name == "member" and attendance.user_id != current_user.id:
        raise NotFoundException("Attendance not found")
    return _attendance_to_response(attendance)


@router.get("/total-visits/{user_id}")
def get_total_visits(
    user_id: int,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Get total visit count for a user."""
    total = attendance_service.get_total_visits(db, user_id, current_user)
    return {"user_id": user_id, "total_visits": total}


def _attendance_to_response(attendance) -> AttendanceResponse:
    return AttendanceResponse(
        id=attendance.id,
        user_id=attendance.user_id,
        check_in_time=attendance.check_in_time,
        check_out_time=attendance.check_out_time,
        notes=attendance.notes,
        marked_by_id=attendance.marked_by_id,
        created_at=attendance.created_at,
    )
