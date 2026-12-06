from datetime import UTC, datetime, timedelta

import jwt
from jwt import InvalidTokenError

ALGORITHM = "HS256"
TOKEN_PURPOSE = "access"


class InvalidAccessToken(ValueError):
    """Raised when a bearer token is invalid or not an access token."""


def validate_signing_secret(secret: str) -> None:
    if len(secret.encode("utf-8")) < 32:
        raise ValueError("authentication signing secret must contain at least 32 bytes")


def create_access_token(
    user_id: int,
    secret: str,
    *,
    issuer: str,
    audience: str,
    lifetime_seconds: int = 3600,
    now: datetime | None = None,
) -> str:
    validate_signing_secret(secret)
    issued_at = now or datetime.now(UTC)
    issued_at = issued_at.astimezone(UTC)
    claims = {
        "sub": str(user_id),
        "iat": issued_at,
        "nbf": issued_at,
        "exp": issued_at + timedelta(seconds=lifetime_seconds),
        "iss": issuer,
        "aud": audience,
        "token_use": TOKEN_PURPOSE,
    }
    return jwt.encode(claims, secret, algorithm=ALGORITHM)


def decode_access_token(token: str, secret: str, *, issuer: str, audience: str) -> int:
    validate_signing_secret(secret)
    try:
        claims = jwt.decode(
            token,
            secret,
            algorithms=[ALGORITHM],
            issuer=issuer,
            audience=audience,
            options={"require": ["sub", "iat", "nbf", "exp", "iss", "aud", "token_use"]},
        )
        if claims.get("token_use") != TOKEN_PURPOSE:
            raise InvalidAccessToken
        subject = claims.get("sub")
        if not isinstance(subject, str) or not subject.isdecimal() or int(subject) < 1:
            raise InvalidAccessToken
        return int(subject)
    except (InvalidTokenError, InvalidAccessToken, TypeError, ValueError) as exc:
        raise InvalidAccessToken from exc
