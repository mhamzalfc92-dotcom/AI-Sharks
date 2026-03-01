"""Users router."""

from typing import Annotated, Any, Optional

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import RequireAdmin, RequireTrainer, get_current_user, get_db_session, get_pagination_params
from app.core.exceptions import NotFoundException
from app.models.user import User

from app.schemas.common import PaginatedResponse, PaginationParams
from app.schemas.user import UserCreate, UserListResponse, UserResponse, UserUpdate
from app.services import user_service

router = APIRouter()


@router.get("", response_model=PaginatedResponse[UserListResponse])
def list_users(
    current_user: Annotated[Any, RequireAdmin],
    db: Annotated[object, Depends(get_db_session)],
    pagination: Annotated[PaginationParams, Depends(get_pagination_params)],
    role: Optional[str] = Query(None, description="Filter by role"),
    search: Optional[str] = Query(None, description="Search by email or name"),
):
    """List all users (admin only)."""
    return user_service.list_users(
        db, pagination, role_filter=role, search=search, current_user=current_user
    )


@router.get("/assigned-members", response_model=list[UserListResponse])
def get_assigned_members(
    current_user: Annotated[Any, RequireTrainer],
    db: Annotated[object, Depends(get_db_session)],
):
    """Get members assigned to current trainer."""
    members = user_service.get_assigned_members(db, current_user.id)
    return [_user_to_list_response(m) for m in members]


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreate,
    current_user: Annotated[Any, RequireAdmin],
    db: Annotated[object, Depends(get_db_session)],
):
    """Create user (admin only)."""
    user = user_service.create_user(db, data)
    return _user_to_response(user)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Get user by ID (self or admin)."""
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise NotFoundException("User not found")
    # Members can only view self
    if current_user.role.name == "member" and current_user.id != user_id:
        raise NotFoundException("User not found")
    return _user_to_response(user)


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    data: UserUpdate,
    current_user: Annotated[Any, Depends(get_current_user)],
    db: Annotated[object, Depends(get_db_session)],
):
    """Update user (self or admin)."""
    user = user_service.update_user(db, user_id, data, current_user)
    return _user_to_response(user)


def _user_to_response(user: User) -> UserResponse:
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


def _user_to_list_response(user: User) -> UserListResponse:
    return UserListResponse(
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
