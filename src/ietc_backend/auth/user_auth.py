from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from supabase_auth.errors import AuthApiError

from ..db.deps import get_db
from ..db.db_config import supabase_client
from ..models.profile import Profile, Roles
from ..schemas.auth import AuthResponse, LoginRequest, ProfileOut, RegisterRequest

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
):
    # 1. Prevent duplicate profile emails before calling Supabase
    existing = db.query(Profile).filter(Profile.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    # 2. Register user in Supabase Auth
    try:
        auth_res = supabase_client.auth.sign_up(
            {
                "email": payload.email,
                "password": payload.password,
                "options": {
                    "data": {
                        "first_name": payload.first_name,
                        "last_name": payload.last_name,
                    }
                },
            }
        )
    except AuthApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=exc.message,
        )

    if not auth_res.user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to create user in Supabase Auth.",
        )

    # 3. Create matching Profile row using Supabase's user UUID
    new_profile = Profile(
        id=UUID(auth_res.user.id),
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=payload.email,
        phone=payload.phone,
        country=payload.country,
        organization=payload.organization,
        job_title=payload.job_title,
        role=Roles.STUDENT,  # Always enforce safe default on public signup
    )

    try:
        db.add(new_profile)
        db.commit()
        db.refresh(new_profile)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save user profile.",
        )

    return AuthResponse(
        message="Registration successful!",
        access_token=auth_res.session.access_token if auth_res.session else None,
        refresh_token=auth_res.session.refresh_token if auth_res.session else None,
        profile=ProfileOut.model_validate(new_profile),
    )


@router.post("/login", response_model=AuthResponse)
def login_user(
    payload: LoginRequest,
    db: Session = Depends(get_db)
):
    # 1. Authenticate credentials via Supabase Auth
    try:
        auth_res = supabase_client.auth.sign_in_with_password(
            {
                "email": payload.email,
                "password": payload.password,
            }
        )
    except AuthApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message or "Invalid email or password.",
        )

    if not auth_res.user or not auth_res.session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    # 2. Fetch matching Profile from PostgreSQL
    profile = db.query(Profile).filter(Profile.id == UUID(auth_res.user.id)).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found.",
        )

    return AuthResponse(
        message="Login successful!",
        access_token=auth_res.session.access_token,
        refresh_token=auth_res.session.refresh_token,
        profile=ProfileOut.model_validate(profile),
    )
