"""Request/response models. Pydantic checks the body before my code runs."""

from pydantic import BaseModel, EmailStr, Field


class Credentials(BaseModel):
    """Used by both /auth/signup and /auth/login."""

    email: EmailStr
    password: str = Field(min_length=6)

    model_config = {
        "json_schema_extra": {
            "example": {"email": "test@example.com", "password": "password123"}
        }
    }


class SignupResponse(BaseModel):
    message: str
    user: dict


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int | None = None
    user: dict


class UserProfile(BaseModel):
    id: str
    email: str | None = None
    created_at: str | None = None


class PublicInfo(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    error: str

    model_config = {"json_schema_extra": {"example": {"error": "Access token required"}}}
