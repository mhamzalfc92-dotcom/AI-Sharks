"""Authentication router."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db_session
from app.core.exceptions import UnauthorizedException
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
)
from app.schemas.user import UserResponse
from app.services import auth_service

router = APIRouter()


@router.post("/register", response_model=UserResponse)
def register(
    data: RegisterRequest,
    db: Annotated[Session, Depends(get_db_session)],
):
    """Register a new member."""
    user = auth_service.register_user(db, data)
    return _user_to_response(user)


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    db: Annotated[Session, Depends(get_db_session)],
):
    """Login and get access + refresh tokens."""
    user = auth_service.authenticate_user(db, data)
    if not user:
        raise UnauthorizedException("Invalid email or password")
    return auth_service.create_tokens_for_user(user, db)


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    data: RefreshTokenRequest,
    db: Annotated[Session, Depends(get_db_session)],
):
    """Refresh access token using refresh token."""
    return auth_service.refresh_tokens(db, data.refresh_token)


@router.post("/logout")
def logout(
    data: RefreshTokenRequest,
    db: Annotated[Session, Depends(get_db_session)],
):
    """Logout - invalidate refresh token."""
    auth_service.logout(db, data.refresh_token)
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: Annotated[Any, Depends(get_current_user)]):
    """Get current user profile."""
    return _user_to_response(current_user)


def _user_to_response(user: User) -> UserResponse:
    """Convert User model to UserResponse."""
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        bio=user.bio,
        is_active=user.is_active,
        role=user.role.name,
        role_id=user.role_id,
        trainer_id=user.trainer_id,
        created_at=user.created_at,
    )
