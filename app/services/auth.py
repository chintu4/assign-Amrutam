from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.models.common import UserRole
from app.models.user import Profile, User


async def register_user(
    session: AsyncSession,
    *,
    email: str,
    password: str,
    role: UserRole,
    first_name: str | None = None,
    last_name: str | None = None,
    phone: str | None = None,
) -> User:
    existing = await session.scalar(select(User).where(User.email == email))
    if existing:
        raise ValueError("Email already registered")

    user = User(email=email, password_hash=hash_password(password), role=role)
    profile = Profile(user=user, first_name=first_name, last_name=last_name, phone=phone)
    session.add_all([user, profile])
    await session.flush()
    return user


async def authenticate(session: AsyncSession, *, email: str, password: str) -> User:
    user = await session.scalar(select(User).where(User.email == email, User.is_active.is_(True)))
    if not user or not verify_password(password, user.password_hash):
        raise ValueError("Invalid credentials")
    return user


def issue_token(user: User) -> str:
    return create_access_token(subject=str(user.id), roles=[user.role.value])
