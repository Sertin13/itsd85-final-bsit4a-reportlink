from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import jwt
from argon2 import Type, extract_parameters

import app.auth.rate_limit as rate_limit_module
from app.api.auth import _dummy_hash
from app.auth.passwords import hash_password, verify_password
from app.auth.rate_limit import FailedLoginLimiter
from app.auth.tokens import InvalidAccessToken, create_access_token, decode_access_token

TEST_SECRET = "synthetic-test-key-only-for-auth-unit-tests-at-least-64-bytes-long"


def test_dummy_password_hash_is_ready_before_first_login_request():
    assert _dummy_hash.cache_info().currsize == 1


def test_password_hash_is_argon2id_randomized_and_verifiable():
    first = hash_password("synthetic-password")
    second = hash_password("synthetic-password")

    assert first.startswith("$argon2id$")
    assert first != second
    parameters = extract_parameters(first)
    assert parameters.type == Type.ID
    assert (parameters.memory_cost, parameters.time_cost, parameters.parallelism) == (65536, 3, 4)
    assert (parameters.salt_len, parameters.hash_len) == (16, 32)
    assert verify_password("synthetic-password", first)
    assert not verify_password("wrong-password", first)


def test_malformed_password_hash_fails_safely():
    assert not verify_password("synthetic-password", "not-an-argon2-hash")


def test_access_token_has_required_claims_and_no_role():
    token = create_access_token(
        42, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    claims = jwt.decode(
        token,
        TEST_SECRET,
        algorithms=["HS256"],
        issuer="reportlink-api",
        audience="reportlink-client",
    )

    assert claims["sub"] == "42"
    assert claims["token_use"] == "access"
    assert set(("iat", "nbf", "exp", "iss", "aud")).issubset(claims)
    assert "role" not in claims


def test_access_token_expiry_and_claim_validation():
    expired = datetime.now(UTC) - timedelta(hours=2)
    token = create_access_token(
        42,
        TEST_SECRET,
        issuer="reportlink-api",
        audience="reportlink-client",
        now=expired,
    )

    try:
        decode_access_token(
            token, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
        )
    except InvalidAccessToken:
        pass
    else:
        raise AssertionError("expired token was accepted")

    missing_claims = jwt.encode({"sub": "42"}, TEST_SECRET, algorithm="HS256")
    try:
        decode_access_token(
            missing_claims,
            TEST_SECRET,
            issuer="reportlink-api",
            audience="reportlink-client",
        )
    except InvalidAccessToken:
        pass
    else:
        raise AssertionError("token missing required claims was accepted")


def test_access_token_rejects_tampering_wrong_key_and_wrong_purpose():
    token = create_access_token(
        42, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    tampered = token[:-1] + ("a" if token[-1] != "a" else "b")
    for candidate, secret in (
        (tampered, TEST_SECRET),
        (token, "different-secret-with-32-bytes-minimum"),
    ):
        try:
            decode_access_token(
                candidate, secret, issuer="reportlink-api", audience="reportlink-client"
            )
        except InvalidAccessToken:
            continue
        raise AssertionError("invalid token was accepted")

    bad_purpose = jwt.encode(
        {
            "sub": "42",
            "iat": 1,
            "nbf": 1,
            "exp": 9_999_999_999,
            "iss": "reportlink-api",
            "aud": "reportlink-client",
            "token_use": "refresh",
        },
        TEST_SECRET,
        algorithm="HS256",
    )
    try:
        decode_access_token(
            bad_purpose, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
        )
    except InvalidAccessToken:
        pass
    else:
        raise AssertionError("wrong purpose was accepted")


def test_access_token_rejects_wrong_issuer_audience_algorithm_and_future_time():
    token = create_access_token(
        42, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    claims = jwt.decode(
        token,
        TEST_SECRET,
        algorithms=["HS256"],
        issuer="reportlink-api",
        audience="reportlink-client",
    )
    candidates = [
        (token, "reportlink-other", "reportlink-client"),
        (token, "reportlink-api", "other-client"),
        (jwt.encode(claims, TEST_SECRET, algorithm="HS384"), "reportlink-api", "reportlink-client"),
        (jwt.encode(claims, key="", algorithm="none"), "reportlink-api", "reportlink-client"),
        (
            create_access_token(
                42,
                TEST_SECRET,
                issuer="reportlink-api",
                audience="reportlink-client",
                now=datetime.now(UTC) + timedelta(hours=1),
            ),
            "reportlink-api",
            "reportlink-client",
        ),
    ]
    for candidate, issuer, audience in candidates:
        try:
            decode_access_token(candidate, TEST_SECRET, issuer=issuer, audience=audience)
        except InvalidAccessToken:
            continue
        raise AssertionError("invalid issuer, audience, algorithm, or timestamp was accepted")


def test_login_limiter_reserves_concurrent_attempts_and_expires_client_keys(monkeypatch):
    clock = [100.0]
    monkeypatch.setattr(rate_limit_module, "monotonic", lambda: clock[0])
    limiter = FailedLoginLimiter(limit=4, window_seconds=10)

    with ThreadPoolExecutor(max_workers=12) as workers:
        reservations = list(workers.map(lambda _: limiter.begin_attempt("192.0.2.1"), range(24)))

    granted = [reservation for reservation, retry_after in reservations if reservation is not None]
    assert len(granted) == 4
    assert all(
        retry_after == 0 for reservation, retry_after in reservations if reservation is not None
    )
    for reservation in granted:
        limiter.record_failure("192.0.2.1", reservation)
    blocked, retry_after = limiter.begin_attempt("192.0.2.1")
    assert blocked is None
    assert 1 <= retry_after <= 10

    clock[0] += 11
    resumed, retry_after = limiter.begin_attempt("192.0.2.2")
    assert resumed is not None
    assert retry_after == 0
    assert "192.0.2.1" not in limiter._failures


def test_login_limiter_success_releases_reservation_and_resets_failures(monkeypatch):
    clock = [200.0]
    monkeypatch.setattr(rate_limit_module, "monotonic", lambda: clock[0])
    limiter = FailedLoginLimiter(limit=2, window_seconds=10)

    failed, _ = limiter.begin_attempt("198.51.100.4")
    limiter.record_failure("198.51.100.4", failed)
    successful, _ = limiter.begin_attempt("198.51.100.4")
    limiter.record_success("198.51.100.4", successful)
    next_attempt, retry_after = limiter.begin_attempt("198.51.100.4")

    assert next_attempt is not None
    assert retry_after == 0
