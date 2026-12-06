import secrets
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import auth_database_session, get_current_user
from app.auth.passwords import hash_password, verify_password
from app.auth.rate_limit import FailedLoginLimiter
from app.auth.tokens import create_access_token, validate_signing_secret
from app.config import Settings
from app.database import DatabaseNotConfigured
from app.models import User
from app.schemas.auth import LoginRequest, LoginResponse, PublicUser

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@lru_cache(maxsize=1)
def _dummy_hash() -> str:
    return hash_password(secrets.token_urlsafe(32))


# Prepare the equalization hash during application import, not on the first
# unknown-account login, so a cold process does not add a second Argon2 pass.
_dummy_hash()


def _limiter(request: Request) -> FailedLoginLimiter:
    return request.app.state.failed_login_limiter


def _client_key(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Authenticate a user",
    responses={
        400: {"description": "Invalid request fields."},
        401: {"description": "Invalid credentials."},
        429: {"description": "Login rate limit exceeded."},
        503: {"description": "Authentication service unavailable."},
    },
)
def login(
    payload: LoginRequest,
    request: Request,
    session: Session = Depends(auth_database_session),
) -> LoginResponse:
    limiter = _limiter(request)
    client_key = _client_key(request)
    reservation, retry_after = limiter.begin_attempt(client_key)
    if reservation is None:
        raise HTTPException(
            status_code=429,
            detail="Too many requests.",
            headers={"Retry-After": str(retry_after)},
        )

    try:
        try:
            normalized_email = str(payload.email).strip().lower()
            user = session.execute(
                select(User.id, User.name, User.email, User.password_hash, User.role).where(
                    func.lower(func.btrim(User.email)) == normalized_email
                )
            ).one_or_none()
        except (DatabaseNotConfigured, SQLAlchemyError) as exc:
            raise HTTPException(
                status_code=503, detail="Authentication service unavailable."
            ) from exc

        password = payload.password.get_secret_value()
        password_matches = (
            verify_password(password, user.password_hash)
            if user is not None
            else verify_password(password, _dummy_hash())
        )
        if user is None or not password_matches or user.role not in {"student", "admin"}:
            if user is not None and (
                not isinstance(user.password_hash, str)
                or not user.password_hash.startswith("$argon2id$")
            ):
                verify_password(password, _dummy_hash())
            limiter.record_failure(client_key, reservation)
            raise HTTPException(
                status_code=401,
                detail="Invalid credentials.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        settings: Settings = request.app.state.settings
        configured_secret = settings.auth_jwt_secret
        secret = configured_secret.get_secret_value() if configured_secret else ""
        try:
            validate_signing_secret(secret)
            token = create_access_token(
                user.id,
                secret,
                issuer=settings.auth_token_issuer,
                audience=settings.auth_token_audience,
                lifetime_seconds=settings.auth_token_lifetime_seconds,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=503, detail="Authentication service unavailable."
            ) from exc

        limiter.record_success(client_key, reservation)
        return LoginResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.auth_token_lifetime_seconds,
            user=PublicUser(id=user.id, name=user.name, email=user.email, role=user.role),
        )
    finally:
        limiter.cancel(client_key, reservation)


@router.get(
    "/me",
    response_model=PublicUser,
    summary="Get the authenticated user",
    responses={
        401: {"description": "Authentication is required."},
        503: {"description": "Authentication service unavailable."},
    },
)
def current_user(user: PublicUser = Depends(get_current_user)) -> PublicUser:
    return user
