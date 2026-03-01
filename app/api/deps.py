"""API dependencies - auth, roles, pagination."""

from typing import Annotated, Any, Generator, List, Optional

from fastapi import Depends, Header, Query
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User
from app.models.user import RoleEnum
from app.schemas.common import PaginationParams


def get_db_session() -> Generator[Session, None, None]:
    """Get database session."""
    yield from get_db()


def get_current_user(
    db: Annotated[Session, Depends(get_db_session)],
    authorization: Annotated[Optional[str], Header()] = None,
) -> Any:
    """Get current authenticated user from JWT."""
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedException("Not authenticated")

    token = authorization.replace("Bearer ", "", 1)
    payload = decode_token(token)
    if not payload:
        raise UnauthorizedException("Invalid or expired token")

    if payload.get("type") != "access":
        raise UnauthorizedException("Invalid token type")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token")

    try:
        user_id_int = int(user_id)
    except ValueError:
        raise UnauthorizedException("Invalid token")

    user = db.get(User, user_id_int)
    if not user:
        raise UnauthorizedException("User not found")

    if not user.is_active:
        raise UnauthorizedException("User is inactive")

    return user


def require_roles(allowed_roles: List[str]):
    """Dependency factory for role-based access."""

    def role_checker(
        current_user: Annotated[Any, Depends(get_current_user)],
    ) -> Any:
        if current_user.role.name not in allowed_roles:
            raise ForbiddenException(
                f"Access denied. Required roles: {', '.join(allowed_roles)}"
            )
        return current_user

    return role_checker


def get_optional_user(
    db: Annotated[Session, Depends(get_db_session)],
    authorization: Annotated[Optional[str], Header()] = None,
) -> Optional[Any]:
    """Get current user if authenticated, else None."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    try:
        return get_current_user(db, authorization)
    except UnauthorizedException:
        return None


# Role-based dependencies
RequireAdmin = Depends(require_roles([RoleEnum.ADMIN.value]))
RequireTrainer = Depends(require_roles([RoleEnum.ADMIN.value, RoleEnum.TRAINER.value]))
RequireMember = Depends(
    require_roles([RoleEnum.ADMIN.value, RoleEnum.TRAINER.value, RoleEnum.MEMBER.value])
)


def get_pagination_params(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
) -> PaginationParams:
    """Get pagination query params."""
    return PaginationParams(page=page, page_size=page_size)
