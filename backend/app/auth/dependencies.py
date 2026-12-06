from collections.abc import Callable, Iterator

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.tokens import InvalidAccessToken, decode_access_token
from app.database import DatabaseNotConfigured
from app.models import User
from app.schemas.auth import PublicUser

_bearer = HTTPBearer(auto_error=False)
_ALLOWED_ROLES = {"student", "admin"}


def auth_database_session(request: Request) -> Iterator[Session]:
    try:
        with request.app.state.database.session() as session:
            yield session
    except (DatabaseNotConfigured, SQLAlchemyError) as exc:
        raise HTTPException(status_code=503, detail="Authentication service unavailable.") from exc


def _signing_secret(request: Request) -> str:
    value = request.app.state.settings.auth_jwt_secret
    secret = value.get_secret_value() if value else ""
    try:
        from app.auth.tokens import validate_signing_secret

        validate_signing_secret(secret)
    except ValueError as exc:
        raise HTTPException(status_code=503, detail="Authentication service unavailable.") from exc
    return secret


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    session: Session = Depends(auth_database_session),
) -> PublicUser:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Authentication is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    settings = request.app.state.settings
    try:
        user_id = decode_access_token(
            credentials.credentials,
            _signing_secret(request),
            issuer=settings.auth_token_issuer,
            audience=settings.auth_token_audience,
        )
    except InvalidAccessToken as exc:
        raise HTTPException(
            status_code=401,
            detail="Authentication is required.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = session.execute(
        select(User.id, User.name, User.email, User.role).where(User.id == user_id)
    ).one_or_none()
    if user is None or user.role not in _ALLOWED_ROLES:
        raise HTTPException(
            status_code=401,
            detail="Authentication is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return PublicUser(id=user.id, name=user.name, email=user.email, role=user.role)


def require_roles(*roles: str) -> Callable:
    """Return a reusable dependency enforcing roles loaded from the database."""
    if not roles or not set(roles).issubset(_ALLOWED_ROLES):
        raise ValueError("at least one supported role is required")

    def enforce_role(user: PublicUser = Depends(get_current_user)) -> PublicUser:
        if user.role not in roles:
            raise HTTPException(
                status_code=403, detail="You are not allowed to perform this action."
            )
        return user

    return enforce_role
