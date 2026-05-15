"""Endpoints de autenticação — registro, login, refresh, logout."""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    create_access_token, create_refresh_token,
    verify_password, get_password_hash,
)
from app.db.session import get_db
from app.schemas.auth import (
    RegisterRequest, RegisterResponse,
    TokenResponse, RefreshRequest,
)
from app.services.user_service import UserService

router = APIRouter()


@router.post("/register", response_model=RegisterResponse, status_code=201)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """UC-01 — Cadastro de novo usuário."""
    service = UserService(db)

    if await service.get_by_email(payload.email):
        raise HTTPException(status_code=409, detail="E-mail já cadastrado.")

    user = await service.create_user(
        full_name=payload.full_name,
        email=payload.email,
        password=payload.password,
    )
    await service.send_verification_email(user)
    return RegisterResponse(id=user.id, email=user.email, status=user.status)


@router.post("/login", response_model=TokenResponse)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db:   AsyncSession = Depends(get_db),
):
    """UC-02 — Login com e-mail e senha."""
    service = UserService(db)
    user = await service.get_by_email(form.username)

    if not user or not verify_password(form.password, user.password_hash or ""):
        await service.increment_failed_logins(user)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha inválidos.",
        )

    if user.locked_until and user.locked_until > __import__("datetime").datetime.utcnow():
        raise HTTPException(status_code=429, detail="Conta temporariamente bloqueada.")

    await service.reset_failed_logins(user)
    access  = create_access_token({"sub": str(user.id)})
    refresh = create_refresh_token({"sub": str(user.id)})
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    """Troca refresh_token por novo par de tokens."""
    from app.core.security import decode_token
    data = decode_token(payload.refresh_token)
    if not data:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado.")

    access  = create_access_token({"sub": data["sub"]})
    refresh = create_refresh_token({"sub": data["sub"]})
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/forgot-password", status_code=200)
async def forgot_password(email: str, db: AsyncSession = Depends(get_db)):
    """UC-15 — Solicita redefinição de senha (resposta genérica)."""
    service = UserService(db)
    user = await service.get_by_email(email)
    if user:
        await service.send_password_reset_email(user)
    # Resposta genérica para não revelar existência do e-mail
    return {"message": "Se o e-mail estiver cadastrado, você receberá um link em breve."}


@router.post("/reset-password", status_code=200)
async def reset_password(token: str, new_password: str, db: AsyncSession = Depends(get_db)):
    """UC-15 — Redefine senha via token."""
    service = UserService(db)
    user = await service.validate_reset_token(token)
    if not user:
        raise HTTPException(status_code=400, detail="Link expirado. Solicite um novo.")

    await service.update_password(user, new_password)
    await service.invalidate_all_sessions(user)
    return {"message": "Senha redefinida com sucesso."}
