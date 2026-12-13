from uuid import UUID
from pydantic import BaseModel, EmailStr, Field
from ..models.profile import Roles

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: str = Field(..., min_length=1)
    last_name: str = Field(..., min_length=1)
    phone: str = Field(..., min_length=5)
    country: str = Field(..., min_length=2)
    organization: str = Field(..., min_length=1)
    job_title: str = Field(..., min_length=1)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class ProfileOut(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    country: str
    organization: str
    job_title: str
    role: Roles

    model_config = {"from_attributes": True}

class AuthResponse(BaseModel):
    message: str
    access_token: str | None = None
    refresh_token: str | None = None
    profile: ProfileOut
