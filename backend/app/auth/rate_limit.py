from collections import deque
from threading import Lock
from time import monotonic
from uuid import uuid4


class FailedLoginLimiter:
    """Process-local sliding window with atomic in-flight login reservations."""

    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self._failures: dict[str, deque[float]] = {}
        self._in_flight: dict[str, dict[str, float]] = {}
        self._lock = Lock()

    def begin_attempt(self, key: str) -> tuple[str | None, int]:
        now = monotonic()
        with self._lock:
            self._sweep(now)
            failures = self._failures.get(key, ())
            reservations = self._in_flight.get(key, {})
            if len(failures) + len(reservations) >= self.limit:
                started = min((*failures, *reservations.values()))
                return None, max(1, int(self.window_seconds - (now - started)))
            reservation = uuid4().hex
            self._in_flight.setdefault(key, {})[reservation] = now
            return reservation, 0

    def record_failure(self, key: str, reservation: str) -> None:
        now = monotonic()
        with self._lock:
            self._release(key, reservation)
            self._failures.setdefault(key, deque()).append(now)
            self._sweep(now)

    def record_success(self, key: str, reservation: str) -> None:
        now = monotonic()
        with self._lock:
            self._release(key, reservation)
            self._failures.pop(key, None)
            self._sweep(now)

    def cancel(self, key: str, reservation: str) -> None:
        with self._lock:
            self._release(key, reservation)

    def _release(self, key: str, reservation: str) -> None:
        reservations = self._in_flight.get(key)
        if reservations is not None:
            reservations.pop(reservation, None)
            if not reservations:
                self._in_flight.pop(key, None)

    def _sweep(self, now: float) -> None:
        cutoff = now - self.window_seconds
        for key, failures in list(self._failures.items()):
            while failures and failures[0] <= cutoff:
                failures.popleft()
            if not failures:
                self._failures.pop(key, None)
        for key, reservations in list(self._in_flight.items()):
            expired = [token for token, started in reservations.items() if started <= cutoff]
            for token in expired:
                reservations.pop(token, None)
            if not reservations:
                self._in_flight.pop(key, None)
