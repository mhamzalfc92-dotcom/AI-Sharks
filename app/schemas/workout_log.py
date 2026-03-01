"""Workout log schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class WorkoutLogCreate(BaseModel):
    """Workout log creation."""

    exercise: str = Field(..., min_length=1, max_length=255)
    weight_kg: float = Field(default=0, ge=0, le=9999)
    reps: int = Field(default=0, ge=0, le=9999)
    sets: int = Field(default=1, ge=1, le=999)
    notes: Optional[str] = None


class WorkoutLogUpdate(BaseModel):
    """Workout log update."""

    exercise: Optional[str] = Field(None, min_length=1, max_length=255)
    weight_kg: Optional[float] = Field(None, ge=0, le=9999)
    reps: Optional[int] = Field(None, ge=0, le=9999)
    sets: Optional[int] = Field(None, ge=1, le=999)
    notes: Optional[str] = None


class WorkoutLogResponse(BaseModel):
    """Workout log response."""

    id: int
    user_id: int
    exercise: str
    weight_kg: float
    reps: int
    sets: int
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
