"""User and Role models."""

import enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Enum, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.attendance import Attendance
    from app.models.workout_tip import WorkoutTip
    from app.models.refresh_token import RefreshToken
    from app.models.workout_log import WorkoutLog


class RoleEnum(str, enum.Enum):
    """User role enum."""

    ADMIN = "admin"
    TRAINER = "trainer"
    MEMBER = "member"


class Role(Base, TimestampMixin):
    """Role model."""

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)

    users: Mapped[List["User"]] = relationship("User", back_populates="role")


class User(Base, TimestampMixin):
    """User model."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
    )
    trainer_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    role: Mapped["Role"] = relationship("Role", back_populates="users")
    trainer: Mapped[Optional["User"]] = relationship(
        "User",
        remote_side=[id],
        back_populates="members",
        foreign_keys=[trainer_id],
    )
    members: Mapped[List["User"]] = relationship(
        "User",
        back_populates="trainer",
        foreign_keys=[trainer_id],
    )
    attendances: Mapped[List["Attendance"]] = relationship(
        "Attendance",
        back_populates="user",
        foreign_keys="Attendance.user_id",
    )
    workout_tips: Mapped[List["WorkoutTip"]] = relationship(
        "WorkoutTip",
        back_populates="created_by_user",
        foreign_keys="WorkoutTip.created_by",
    )
    refresh_tokens: Mapped[List["RefreshToken"]] = relationship(
        "RefreshToken",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    workout_logs: Mapped[List["WorkoutLog"]] = relationship(
        "WorkoutLog",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("ix_users_email_active", "email", "is_active"),
    )
