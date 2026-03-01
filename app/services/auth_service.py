"""Authentication service."""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from app.models.refresh_token import RefreshToken
from app.models.user import Role, User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse


def register_user(db: Session, data: RegisterRequest, role_name: str = "member") -> User:
    """Register a new user."""
    existing = db.execute(select(User).where(User.email == data.email)).scalar_one_or_none()
    if existing:
        raise ConflictException("Email already registered")

    role = db.execute(select(Role).where(Role.name == role_name)).scalar_one_or_none()
    if not role:
        role = Role(name=role_name)
        db.add(role)
        db.flush()

    user = User(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        full_name=data.full_name,
        phone=data.phone,
        role_id=role.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, data: LoginRequest) -> Optional[User]:
    """Authenticate user by email and password."""
    user = db.execute(select(User).where(User.email == data.email)).scalar_one_or_none()
    if not user or not verify_password(data.password, user.hashed_password):
        return None
    if not user.is_active:
        return None
    return user


def create_tokens_for_user(user: User, db: Session) -> TokenResponse:
    """Create access and refresh tokens."""
    jti = str(uuid.uuid4())
    access_token = create_access_token(
        subject=str(user.id),
        extra_claims={"role": user.role.name, "email": user.email},
    )
    refresh_token = create_refresh_token(subject=str(user.id), jti=jti)

    # Store refresh token for invalidation
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db_refresh = RefreshToken(
        jti=jti,
        user_id=user.id,
        expires_at=expires_at,
    )
    db.add(db_refresh)
    db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


def refresh_tokens(db: Session, refresh_token_str: str) -> TokenResponse:
    """Refresh access token using refresh token."""
    payload = decode_token(refresh_token_str)
    if not payload:
        raise UnauthorizedException("Invalid refresh token")

    if payload.get("type") != "refresh":
        raise UnauthorizedException("Invalid token type")

    jti = payload.get("jti")
    if not jti:
        raise UnauthorizedException("Invalid refresh token")

    db_token = (
        db.execute(select(RefreshToken).where(RefreshToken.jti == jti))
        .scalar_one_or_none()
    )
    if not db_token:
        raise UnauthorizedException("Refresh token not found")
    if db_token.revoked:
        raise UnauthorizedException("Refresh token has been revoked")
    if db_token.expires_at < datetime.now(timezone.utc):
        raise UnauthorizedException("Refresh token has expired")

    user = db.get(User, db_token.user_id)
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or inactive")

    # Revoke old refresh token
    db_token.revoked = True
    db.commit()

    return create_tokens_for_user(user, db)


def logout(db: Session, refresh_token_str: str) -> None:
    """Invalidate refresh token (logout)."""
    payload = decode_token(refresh_token_str)
    if not payload:
        return

    jti = payload.get("jti")
    if not jti:
        return

    db_token = (
        db.execute(select(RefreshToken).where(RefreshToken.jti == jti))
        .scalar_one_or_none()
    )
    if db_token:
        db_token.revoked = True
        db.commit()
