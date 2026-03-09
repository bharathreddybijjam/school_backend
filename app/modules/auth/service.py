from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from hashlib import sha256
from datetime import UTC, datetime

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.modules.auth.schemas import TokenPair
from app.modules.auth.models import RevokedRefreshToken
from app.modules.roles_permissions.models import Role
from app.modules.users.models import User, UserRole


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def login(self, email: str, password: str) -> TokenPair:
        result = await self.db.execute(select(User).where(User.email == email, User.is_active.is_(True)))
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        return TokenPair(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )

    async def register(
        self,
        email: str,
        full_name: str,
        password: str,
        mobile: str | None = None,
        school_id: str | None = None,
        role: str = "school_admin",
    ) -> User:
        existing = await self.db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        user = User(
            email=email,
            full_name=full_name,
            password_hash=hash_password(password),
            mobile=mobile,
            school_id=school_id,
            is_active=True,
        )
        self.db.add(user)
        await self.db.flush()

        role_result = await self.db.execute(select(Role).where(Role.name == role))
        role_obj = role_result.scalar_one_or_none()
        if role_obj is None:
            role_obj = Role(name=role, description=f"Auto-created role: {role}")
            self.db.add(role_obj)
            await self.db.flush()

        self.db.add(UserRole(user_id=user.id, role_id=role_obj.id, school_id=school_id))

        await self.db.refresh(user)
        return user

    async def refresh_access_token(self, refresh_token: str) -> str:
        token_hash = self._hash_token(refresh_token)
        revoked = await self.db.execute(
            select(RevokedRefreshToken.id).where(RevokedRefreshToken.token_hash == token_hash)
        )
        if revoked.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked")

        try:
            payload = decode_token(refresh_token)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        subject = payload.get("sub")
        if not subject:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")

        return create_access_token(subject)

    async def logout(self, user_id: str, refresh_token: str) -> None:
        try:
            payload = decode_token(refresh_token)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token type")

        subject = payload.get("sub")
        if subject != user_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token subject mismatch")

        exp = payload.get("exp")
        if not exp:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token payload")

        expires_at = datetime.fromtimestamp(exp, tz=UTC)
        token_hash = self._hash_token(refresh_token)
        existing = await self.db.execute(
            select(RevokedRefreshToken.id).where(RevokedRefreshToken.token_hash == token_hash)
        )
        if existing.scalar_one_or_none():
            return

        self.db.add(
            RevokedRefreshToken(
                token_hash=token_hash,
                user_id=user_id,
                expires_at=expires_at,
                revoked_reason="logout",
            )
        )

    async def get_user_role(self, user_id: str) -> str:
        stmt = (
            select(Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == user_id)
            .limit(1)
        )
        result = await self.db.execute(stmt)
        role_name = result.scalar_one_or_none()
        return role_name or "school_admin"

    @staticmethod
    def _hash_token(token: str) -> str:
        return sha256(token.encode("utf-8")).hexdigest()
