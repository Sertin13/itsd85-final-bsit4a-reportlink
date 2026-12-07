from math import ceil
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import auth_database_session, get_current_user, require_roles
from app.models import Location, Report
from app.schemas.auth import PublicUser
from app.schemas.locations import (
    LocationCreate,
    LocationPage,
    LocationRead,
    LocationSortField,
    LocationUpdate,
    SortOrder,
)

router = APIRouter(prefix="/api/v1/locations", tags=["Locations"])


def _unavailable(session: Session) -> HTTPException:
    session.rollback()
    return HTTPException(status_code=503, detail="Location service unavailable.")


def _is_integrity_error(exc: IntegrityError, sqlstate: str, constraint: str | None = None) -> bool:
    original = exc.orig
    if getattr(original, "sqlstate", None) != sqlstate:
        return False
    return (
        constraint is None
        or getattr(getattr(original, "diag", None), "constraint_name", None) == constraint
    )


def _duplicate_location(
    session: Session, building: str, room: str, *, exclude_id: int | None = None
) -> bool:
    statement = select(Location.id).where(Location.building == building, Location.room == room)
    if exclude_id is not None:
        statement = statement.where(Location.id != exclude_id)
    return session.scalar(statement.limit(1)) is not None


@router.get(
    "",
    response_model=LocationPage,
    summary="List locations",
    operation_id="list_locations",
    description="Any authenticated student or administrator may list locations. Search, sorting, and pagination are bounded and deterministic.",
    responses={
        400: {"description": "Invalid query parameters."},
        401: {"description": "Authentication required."},
        500: {"description": "Unexpected sanitized server error."},
        503: {"description": "Location service unavailable."},
    },
)
def list_locations(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    search: Annotated[str | None, Query(max_length=200)] = None,
    sort_by: LocationSortField = "building",
    sort_order: SortOrder = "desc",
    current_user: PublicUser = Depends(get_current_user),
    session: Session = Depends(auth_database_session),
) -> LocationPage:
    filters = []
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        filters.append(or_(Location.building.ilike(pattern), Location.room.ilike(pattern)))

    try:
        total = session.scalar(select(func.count()).select_from(Location).where(*filters)) or 0
        total_pages = ceil(total / page_size) if total else 0
        if page > total_pages:
            locations = []
        else:
            sort_column = getattr(Location, sort_by)
            ordered = sort_column.asc() if sort_order == "asc" else sort_column.desc()
            tie_breaker = Location.id.asc() if sort_order == "asc" else Location.id.desc()
            locations = session.scalars(
                select(Location)
                .where(*filters)
                .order_by(ordered, tie_breaker)
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()
    except SQLAlchemyError as exc:
        raise _unavailable(session) from exc

    return LocationPage(
        items=[LocationRead.model_validate(location) for location in locations],
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total_pages,
    )


@router.post(
    "",
    response_model=LocationRead,
    status_code=201,
    summary="Create location",
    operation_id="create_location",
    description="Administrator only. Building and room are trimmed and must be unique as a case-sensitive pair.",
    responses={
        400: {"description": "Invalid location input."},
        401: {"description": "Authentication required."},
        403: {"description": "Administrator role required."},
        409: {"description": "Building and room pair already exists."},
        500: {"description": "Unexpected sanitized server error."},
        503: {"description": "Location service unavailable."},
    },
)
def create_location(
    payload: LocationCreate,
    response: Response,
    current_user: PublicUser = Depends(require_roles("admin")),
    session: Session = Depends(auth_database_session),
) -> LocationRead:
    try:
        if _duplicate_location(session, payload.building, payload.room):
            raise HTTPException(status_code=409, detail="Location already exists.")
        location = Location(building=payload.building, room=payload.room)
        session.add(location)
        session.commit()
        session.refresh(location)
    except HTTPException:
        session.rollback()
        raise
    except IntegrityError as exc:
        session.rollback()
        if _is_integrity_error(exc, "23505", "uq_locations_building_room"):
            raise HTTPException(status_code=409, detail="Location already exists.") from exc
        raise _unavailable(session) from exc
    except SQLAlchemyError as exc:
        raise _unavailable(session) from exc
    response.headers["Location"] = f"/api/v1/locations/{location.id}"
    return LocationRead.model_validate(location)


@router.get(
    "/{id}",
    response_model=LocationRead,
    summary="Get location",
    operation_id="get_location",
    description="Any authenticated student or administrator may retrieve a location.",
    responses={
        400: {"description": "Invalid location identifier."},
        401: {"description": "Authentication required."},
        404: {"description": "Location not found."},
        500: {"description": "Unexpected sanitized server error."},
        503: {"description": "Location service unavailable."},
    },
)
def get_location(
    location_id: Annotated[int, Path(alias="id", gt=0, le=9223372036854775807)],
    current_user: PublicUser = Depends(get_current_user),
    session: Session = Depends(auth_database_session),
) -> LocationRead:
    try:
        location = session.get(Location, location_id)
    except SQLAlchemyError as exc:
        raise _unavailable(session) from exc
    if location is None:
        raise HTTPException(status_code=404, detail="Location not found.")
    return LocationRead.model_validate(location)


@router.patch(
    "/{id}",
    response_model=LocationRead,
    summary="Edit location",
    operation_id="edit_location",
    description="Administrator only. Building and room are trimmed; existing reports remain linked to this location identifier.",
    responses={
        400: {"description": "Invalid location fields."},
        401: {"description": "Authentication required."},
        403: {"description": "Administrator role required."},
        404: {"description": "Location not found."},
        409: {"description": "Building and room pair already exists."},
        500: {"description": "Unexpected sanitized server error."},
        503: {"description": "Location service unavailable."},
    },
)
def update_location(
    location_id: Annotated[int, Path(alias="id", gt=0, le=9223372036854775807)],
    payload: LocationUpdate,
    current_user: PublicUser = Depends(require_roles("admin")),
    session: Session = Depends(auth_database_session),
) -> LocationRead:
    try:
        location = session.scalar(
            select(Location).where(Location.id == location_id).with_for_update()
        )
        if location is None:
            raise HTTPException(status_code=404, detail="Location not found.")
        values = payload.model_dump(exclude_unset=True)
        building = values.get("building", location.building)
        room = values.get("room", location.room)
        if _duplicate_location(session, building, room, exclude_id=location_id):
            raise HTTPException(status_code=409, detail="Location already exists.")
        for field, value in values.items():
            setattr(location, field, value)
        session.commit()
        session.refresh(location)
    except HTTPException:
        session.rollback()
        raise
    except IntegrityError as exc:
        session.rollback()
        if _is_integrity_error(exc, "23505", "uq_locations_building_room"):
            raise HTTPException(status_code=409, detail="Location already exists.") from exc
        raise _unavailable(session) from exc
    except SQLAlchemyError as exc:
        raise _unavailable(session) from exc
    return LocationRead.model_validate(location)


@router.delete(
    "/{id}",
    status_code=204,
    summary="Delete location",
    operation_id="delete_location",
    description="Administrator only. A location referenced by any report cannot be deleted.",
    responses={
        400: {"description": "Invalid location identifier."},
        401: {"description": "Authentication required."},
        403: {"description": "Administrator role required."},
        404: {"description": "Location not found."},
        409: {"description": "Location is referenced by a report."},
        500: {"description": "Unexpected sanitized server error."},
        503: {"description": "Location service unavailable."},
    },
)
def delete_location(
    location_id: Annotated[int, Path(alias="id", gt=0, le=9223372036854775807)],
    response: Response,
    current_user: PublicUser = Depends(require_roles("admin")),
    session: Session = Depends(auth_database_session),
) -> None:
    try:
        location = session.get(Location, location_id)
        if location is None:
            raise HTTPException(status_code=404, detail="Location not found.")
        reference = session.scalar(
            select(Report.id).where(Report.location_id == location_id).limit(1)
        )
        if reference is not None:
            raise HTTPException(status_code=409, detail="Location is referenced by a report.")
        session.delete(location)
        session.commit()
    except HTTPException:
        session.rollback()
        raise
    except IntegrityError as exc:
        session.rollback()
        if _is_integrity_error(exc, "23503"):
            raise HTTPException(
                status_code=409, detail="Location is referenced by a report."
            ) from exc
        raise _unavailable(session) from exc
    except SQLAlchemyError as exc:
        raise _unavailable(session) from exc
    response.status_code = 204
