"""Workout Tip model."""

import enum
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User


class WorkoutCategoryEnum(str, enum.Enum):
    """Workout tip category."""

    STRENGTH = "strength"
    CARDIO = "cardio"
    NUTRITION = "nutrition"
    RECOVERY = "recovery"


class VisibilityEnum(str, enum.Enum):
    """Tip visibility."""

    ALL = "all"  # visible to all members
    TRAINER_SPECIFIC = "trainer_specific"  # only members assigned to creator


class WorkoutTip(Base, TimestampMixin):
    """Workout tip model."""

    __tablename__ = "workout_tips"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    visibility: Mapped[str] = mapped_column(String(50), default="all", nullable=False)
    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    created_by_user: Mapped["User"] = relationship(
        "User",
        back_populates="workout_tips",
        foreign_keys=[created_by],
    )

    __table_args__ = (
        Index("ix_workout_tips_category", "category"),
        Index("ix_workout_tips_created_by", "created_by"),
    )
