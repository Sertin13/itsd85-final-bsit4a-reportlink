from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import auth_database_session, require_roles
from app.models import DetectionLog
from app.schemas.auth import PublicUser
from app.schemas.detection_logs import DetectionLogPage, DetectionLogRead

router = APIRouter(prefix="/api/v1/detection-logs", tags=["Detection Logs"])


@router.get(
    "",
    response_model=DetectionLogPage,
    summary="List detection logs",
    operation_id="list_detection_logs",
    description=(
        "Administrator only. Returns minimized detection metadata and candidate IDs/scores; "
        "report text, user names, email addresses, and credentials are never logged or returned. "
        "Retention remains subject to the pending written policy."
    ),
    responses={
        400: {"description": "Invalid filters."},
        401: {"description": "Authentication required."},
        403: {"description": "Administrator role required."},
        503: {"description": "Detection-log service unavailable."},
    },
)
def list_detection_logs(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    user_id: Annotated[int | None, Query(gt=0)] = None,
    outcome: Annotated[str | None, Query(min_length=1, max_length=30)] = None,
    report_id: Annotated[int | None, Query(gt=0)] = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    _current_user: PublicUser = Depends(require_roles("admin")),
    session: Session = Depends(auth_database_session),
) -> DetectionLogPage:
    if (
        (date_from is not None and date_from.utcoffset() is None)
        or (date_to is not None and date_to.utcoffset() is None)
        or (date_from is not None and date_to is not None and date_from > date_to)
    ):
        raise HTTPException(status_code=400, detail="Invalid date range.")
    filters = []
    if user_id is not None:
        filters.append(DetectionLog.user_id == user_id)
    if outcome is not None:
        filters.append(DetectionLog.outcome == outcome)
    if report_id is not None:
        filters.append(DetectionLog.report_id == report_id)
    if date_from is not None:
        filters.append(DetectionLog.timestamp >= date_from)
    if date_to is not None:
        filters.append(DetectionLog.timestamp <= date_to)
    try:
        total = session.scalar(select(func.count()).select_from(DetectionLog).where(*filters)) or 0
        entries = session.scalars(
            select(DetectionLog)
            .where(*filters)
            .order_by(DetectionLog.timestamp.desc(), DetectionLog.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
    except SQLAlchemyError as exc:
        session.rollback()
        raise HTTPException(status_code=503, detail="Detection-log service unavailable.") from exc
    return DetectionLogPage(
        items=[DetectionLogRead.model_validate(item) for item in entries],
        page=page,
        page_size=page_size,
        total=total,
    )
