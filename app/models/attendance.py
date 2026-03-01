"""Attendance model."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Index, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User


class Attendance(Base, TimestampMixin):
    """Attendance tracking model."""

    __tablename__ = "attendance"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    check_in_time: Mapped[datetime] = mapped_column(nullable=False)
    check_out_time: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    marked_by_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    user: Mapped["User"] = relationship(
        "User",
        back_populates="attendances",
        foreign_keys=[user_id],
    )
    marked_by: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[marked_by_id],
    )

    __table_args__ = (
        Index("ix_attendance_user_id_date", "user_id", "check_in_time"),
        Index("ix_attendance_check_in_time", "check_in_time"),
    )
