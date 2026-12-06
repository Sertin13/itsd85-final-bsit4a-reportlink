from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

_password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)


def hash_password(password: str) -> str:
    """Return an Argon2id v19 password hash with the documented Task 005 parameters."""
    return _password_hasher.hash(password)


def verify_password(password: str, encoded_hash: str) -> bool:
    """Verify a password, treating corrupt or incompatible stored hashes as a mismatch."""
    try:
        return _password_hasher.verify(encoded_hash, password)
    except (VerifyMismatchError, InvalidHashError, VerificationError, TypeError, ValueError):
        return False
