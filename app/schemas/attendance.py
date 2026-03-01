"""Attendance schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AttendanceBase(BaseModel):
    """Base attendance schema."""

    user_id: int
    check_in_time: datetime
    check_out_time: Optional[datetime] = None
    notes: Optional[str] = None


class AttendanceCreate(BaseModel):
    """Attendance creation (for trainer marking)."""

    user_id: int
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    notes: Optional[str] = None


class AttendanceMemberCheckIn(BaseModel):
    """Member self check-in."""

    notes: Optional[str] = None


class AttendanceUpdate(BaseModel):
    """Attendance update (check-out)."""

    check_out_time: Optional[datetime] = None
    notes: Optional[str] = None


class AttendanceResponse(BaseModel):
    """Attendance response."""

    id: int
    user_id: int
    check_in_time: datetime
    check_out_time: Optional[datetime] = None
    notes: Optional[str] = None
    marked_by_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AttendanceSummary(BaseModel):
    """Monthly attendance summary."""

    total_visits: int
    month: int
    year: int
    user_id: Optional[int] = None
