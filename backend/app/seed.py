"""Idempotently seed non-personal sample locations in a local database."""

from sqlalchemy import select

from app.config import Settings
from app.database import Database
from app.models import Location

SAMPLE_LOCATIONS = (
    ("Sample Building", "Room 101"),
    ("Sample Building", "Room 102"),
)


def seed_locations(settings: Settings | None = None) -> int:
    configured = settings or Settings()
    if configured.app_env == "production":
        raise RuntimeError("Synthetic seed data is disabled in production")
    database = Database(configured)
    inserted = 0
    try:
        with database.transaction() as session:
            existing = set(session.execute(select(Location.building, Location.room)))
            for building, room in SAMPLE_LOCATIONS:
                if (building, room) not in existing:
                    session.add(Location(building=building, room=room))
                    inserted += 1
        return inserted
    finally:
        database.dispose()


if __name__ == "__main__":
    print(f"Inserted {seed_locations()} synthetic location(s).")
