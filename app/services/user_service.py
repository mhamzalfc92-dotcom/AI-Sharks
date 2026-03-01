"""User service."""

from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, ForbiddenException, NotFoundException
from app.core.security import get_password_hash
from app.models.user import Role, RoleEnum, User
from app.schemas.common import PaginationParams, PaginatedResponse
from app.schemas.user import UserCreate, UserListResponse, UserUpdate


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Get user by ID."""
    return db.get(User, user_id)


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email."""
    return db.execute(select(User).where(User.email == email)).scalar_one_or_none()


def get_role_by_name(db: Session, name: str) -> Optional[Role]:
    """Get role by name."""
    return db.execute(select(Role).where(Role.name == name)).scalar_one_or_none()


def get_or_create_role(db: Session, name: str) -> Role:
    """Get or create role."""
    role = get_role_by_name(db, name)
    if not role:
        role = Role(name=name)
        db.add(role)
        db.commit()
        db.refresh(role)
    return role


def create_user(db: Session, data: UserCreate, created_by_id: Optional[int] = None) -> User:
    """Create user (admin only)."""
    existing = get_user_by_email(db, data.email)
    if existing:
        raise ConflictException("Email already registered")

    role = get_or_create_role(db, data.role.value)
    user = User(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        full_name=data.full_name,
        phone=data.phone,
        bio=data.bio,
        role_id=role.id,
        trainer_id=data.trainer_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(
    db: Session,
    user_id: int,
    data: UserUpdate,
    current_user: User,
) -> User:
    """Update user."""
    user = get_user_by_id(db, user_id)
    if not user:
        raise NotFoundException("User not found")

    # Members can only update their own profile (limited fields)
    if current_user.role.name == RoleEnum.MEMBER.value:
        if current_user.id != user_id:
            raise ForbiddenException("Cannot update other users")
        # Members can only update full_name, phone, bio
        if data.full_name is not None:
            user.full_name = data.full_name
        if data.phone is not None:
            user.phone = data.phone
        if data.bio is not None:
            user.bio = data.bio
        # Ignore is_active, trainer_id for members
    else:
        # Admin/Trainer can update more
        if data.full_name is not None:
            user.full_name = data.full_name
        if data.phone is not None:
            user.phone = data.phone
        if data.bio is not None:
            user.bio = data.bio
        if data.is_active is not None:
            user.is_active = data.is_active
        if data.trainer_id is not None:
            user.trainer_id = data.trainer_id

    db.commit()
    db.refresh(user)
    return user


def list_users(
    db: Session,
    pagination: PaginationParams,
    role_filter: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = None,
) -> PaginatedResponse[UserListResponse]:
    """List users with pagination and filters (admin only or trainers see members)."""
    query = select(User)

    if role_filter:
        role = get_role_by_name(db, role_filter)
        if role:
            query = query.where(User.role_id == role.id)

    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            (User.email.ilike(search_pattern)) | (User.full_name.ilike(search_pattern))
        )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = db.execute(count_query).scalar() or 0

    # Paginate
    query = query.offset(pagination.offset).limit(pagination.page_size).order_by(User.id)
    result = db.execute(query).scalars().all()

    def _to_list_response(u: User) -> UserListResponse:
        return UserListResponse(
            id=u.id,
            email=u.email,
            full_name=u.full_name,
            phone=u.phone,
            bio=u.bio,
            is_active=u.is_active,
            role=u.role.name,
            role_id=u.role_id,
            trainer_id=u.trainer_id,
            created_at=u.created_at,
        )

    return PaginatedResponse.create(
        items=[_to_list_response(u) for u in result],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


def get_assigned_members(db: Session, trainer_id: int) -> List[User]:
    """Get members assigned to a trainer."""
    return list(db.execute(select(User).where(User.trainer_id == trainer_id)).scalars().all())
