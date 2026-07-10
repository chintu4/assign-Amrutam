from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.common import UserRole
from app.schemas.auth import AuthTokenResponse, LoginRequest, RegisterRequest, UserResponse
from app.services.auth import authenticate, issue_token, register_user

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, session: AsyncSession = Depends(get_db)):
    try:
        role = UserRole(payload.role)
        user = await register_user(
            session,
            email=payload.email,
            password=payload.password,
            role=role,
            first_name=payload.first_name,
            last_name=payload.last_name,
            phone=payload.phone,
        )
        await session.commit()
    except ValueError as exc:
        await session.rollback()
        status_code_ = (
            status.HTTP_409_CONFLICT
            if str(exc) == "Email already registered"
            else status.HTTP_400_BAD_REQUEST
        )
        raise HTTPException(status_code=status_code_, detail=str(exc)) from exc
    return UserResponse(
        id=str(user.id), email=user.email, role=user.role.value, is_active=user.is_active
    )


@router.post("/login", response_model=AuthTokenResponse)
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_db)):
    try:
        user = await authenticate(session, email=payload.email, password=payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    return AuthTokenResponse(access_token=issue_token(user))


@router.get("/me", response_model=UserResponse)
async def me(user=Depends(get_current_user)):
    return UserResponse(
        id=str(user.id), email=user.email, role=user.role.value, is_active=user.is_active
    )
