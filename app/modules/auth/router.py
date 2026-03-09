from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.dependencies import get_current_user
from app.modules.auth.credentials import ROLE_CREDENTIALS
from app.modules.auth.schemas import (
    AccessTokenResponse,
    AuthUserResponse,
    LoginRequest,
    LogoutRequest,
    MessageResponse,
    PhoneLoginResponse,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
)
from app.modules.auth.service import AuthService

router = APIRouter()


@router.post("/register", response_model=AuthUserResponse)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)) -> AuthUserResponse:
    service = AuthService(db)
    user = await service.register(
        email=payload.email,
        full_name=payload.full_name,
        password=payload.password,
        mobile=payload.mobile,
        school_id=payload.school_id,
        role=payload.role,
    )
    role = await service.get_user_role(user.id)
    await db.commit()
    return AuthUserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        mobile=user.mobile,
        school_id=user.school_id,
        role=role,
    )


@router.post("/login", response_model=PhoneLoginResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> PhoneLoginResponse:
    creds = ROLE_CREDENTIALS.get(payload.phone_number)
    if not creds:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number credentials",
        )
    return PhoneLoginResponse(
        role=creds["role"],
        user_name=creds["user_name"],
        redirect_route=creds["redirect_route"],
    )


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)) -> AccessTokenResponse:
    service = AuthService(db)
    token = await service.refresh_access_token(payload.refresh_token)
    return AccessTokenResponse(access_token=token)


@router.get("/me", response_model=AuthUserResponse)
async def me(current_user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> AuthUserResponse:
    service = AuthService(db)
    role = await service.get_user_role(current_user.id)
    return AuthUserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        mobile=current_user.mobile,
        school_id=current_user.school_id,
        role=role,
    )


@router.post("/logout", response_model=MessageResponse)
async def logout(
    payload: LogoutRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    service = AuthService(db)
    await service.logout(current_user.id, payload.refresh_token)
    await db.commit()
    return MessageResponse(message="Logged out successfully")
