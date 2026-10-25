from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import verify_password, create_access_token
from app.db.session import get_db
from app.db.models import Admin
from app.schemas.admin import LoginRequest, LoginResponse, AdminProfileResponse
from app.api.deps import get_current_admin
from app.core.rate_limiter import rate_limit_login

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/login",
    response_model=LoginResponse,
    dependencies=[Depends(rate_limit_login)],
    summary="Login Admin Biro / Super Admin Kampus UMB",
    description="Memvalidasi email dan kata sandi petugas biro, lalu menerbitkan JWT Bearer Token.",
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
):
    email_clean = payload.email.strip().lower()
    admin = db.execute(select(Admin).where(Admin.email == email_clean)).scalar_one_or_none()

    if not admin or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau kata sandi yang Anda masukkan salah.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token_payload = {
        "sub": str(admin.id),
        "email": admin.email,
        "name": admin.name,
        "role": admin.role,
        "biro": admin.biro,
    }
    token = create_access_token(data=token_payload, expires_delta=expires_delta)

    return LoginResponse(
        access_token=token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        admin={
            "id": admin.id,
            "email": admin.email,
            "name": admin.name,
            "role": admin.role,
            "biro": admin.biro,
        },
    )


@router.get(
    "/me",
    response_model=AdminProfileResponse,
    summary="Profil Admin Aktif",
    description="Mengembalikan informasi identitas dan biro dari admin yang sedang login.",
)
def get_me(
    current_admin: Admin = Depends(get_current_admin),
):
    return AdminProfileResponse(
        id=current_admin.id,
        email=current_admin.email,
        name=current_admin.name,
        role=current_admin.role,
        biro=current_admin.biro,
    )
