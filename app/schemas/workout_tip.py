"""Workout tip schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.workout_tip import WorkoutCategoryEnum, VisibilityEnum


class WorkoutTipBase(BaseModel):
    """Base workout tip schema."""

    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    category: WorkoutCategoryEnum
    visibility: VisibilityEnum = VisibilityEnum.ALL


class WorkoutTipCreate(WorkoutTipBase):
    """Workout tip creation."""

    pass


class WorkoutTipUpdate(BaseModel):
    """Workout tip update."""

    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    category: Optional[WorkoutCategoryEnum] = None
    visibility: Optional[VisibilityEnum] = None


class WorkoutTipResponse(WorkoutTipBase):
    """Workout tip response."""

    id: int
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True
