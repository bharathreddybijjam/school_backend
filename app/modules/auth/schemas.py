from pydantic import BaseModel, EmailStr


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    mobile: str | None = None
    school_id: str | None = None
    role: str = "school_admin"


class LoginRequest(BaseModel):
    phone_number: str


class PhoneLoginResponse(BaseModel):
    role: str
    user_name: str
    redirect_route: str
    access_token: str = "mock_access"
    refresh_token: str = "mock_refresh"
    token_type: str = "bearer"


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LogoutRequest(BaseModel):
    refresh_token: str


class MessageResponse(BaseModel):
    message: str


class AuthUserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    mobile: str | None = None
    school_id: str | None = None
    role: str
