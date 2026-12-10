from math import ceil
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from sqlalchemy import func, or_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import auth_database_session, get_current_user, require_roles
from app.models import DetectionLog, Location, Report, ReportHistory, User
from app.schemas.auth import PublicUser
from app.schemas.reports import (
    REPORT_CATEGORY_ORDER,
    AdminGroupedReportPage,
    AdminGroupedReportRead,
    History,
    HistoryList,
    ReportCategoryFilter,
    ReportCreate,
    ReportLocationGroup,
    ReportLocationGroupPage,
    ReportPage,
    ReportRead,
    ReportSortField,
    ReportStatus,
    ReportUpdate,
    SortOrder,
    StatusChange,
)

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"])


def _unavailable(session: Session, exc: SQLAlchemyError) -> HTTPException:
    session.rollback()
    return HTTPException(status_code=503, detail="Report service unavailable.")


def _accessible_report(
    session: Session,
    report_id: int,
    current_user: PublicUser,
    *,
    for_update: bool = False,
) -> Report:
    statement = select(Report).where(Report.id == report_id)
    if current_user.role == "student":
        statement = statement.where(Report.user_id == current_user.id)
    if for_update:
        statement = statement.with_for_update()
    report = session.scalar(statement)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report


def _report_search_filters(search: str | None) -> list:
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        return [or_(Report.title.ilike(pattern), Report.description.ilike(pattern))]
    return []


@router.get(
    "",
    response_model=ReportPage,
    summary="List reports",
    operation_id="list_reports",
    description="Students see only their own reports; administrators may list all reports. Search, filters, sorting, and pagination are applied within that authorization scope.",
    responses={
        400: {"description": "Invalid query parameters."},
        401: {"description": "Authentication required."},
        503: {"description": "Report service unavailable."},
        500: {"description": "Unexpected sanitized server error."},
    },
)
def list_reports(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    search: Annotated[str | None, Query(max_length=2000)] = None,
    status: ReportStatus | None = None,
    location_id: Annotated[int | None, Query(gt=0)] = None,
    category: ReportCategoryFilter | None = None,
    sort_by: ReportSortField = "created_at",
    sort_order: SortOrder = "desc",
    current_user: PublicUser = Depends(get_current_user),
    session: Session = Depends(auth_database_session),
) -> ReportPage:
    filters = []
    if current_user.role == "student":
        filters.append(Report.user_id == current_user.id)
    if status is not None:
        filters.append(Report.status == status)
    if location_id is not None:
        filters.append(Report.location_id == location_id)
    if category is not None:
        filters.append(Report.category == category)
    filters.extend(_report_search_filters(search))

    try:
        total = session.scalar(select(func.count()).select_from(Report).where(*filters)) or 0
        total_pages = ceil(total / page_size) if total else 0
        if page > total_pages:
            reports = []
        else:
            sort_column = getattr(Report, sort_by)
            ordered = sort_column.asc() if sort_order == "asc" else sort_column.desc()
            tie_breaker = Report.id.asc() if sort_order == "asc" else Report.id.desc()
            reports = session.scalars(
                select(Report)
                .where(*filters)
                .order_by(ordered, tie_breaker)
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()
    except SQLAlchemyError as exc:
        raise _unavailable(session, exc) from exc

    return ReportPage(
        items=[ReportRead.model_validate(report) for report in reports],
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total_pages,
    )


@router.post(
    "",
    response_model=ReportRead,
    status_code=201,
    summary="Create a facility report",
    operation_id="create_report",
    description="The student-only rule is provisional pending an authorized policy decision; administrators currently receive 403. The server assigns owner and pending status and creates initial history atomically. An optional detection_log_id must belong to the authenticated student and must not already be associated; the report, initial history, and association commit together.",
    responses={
        400: {"description": "Invalid report input."},
        404: {"description": "Detection log not found or inaccessible."},
        409: {"description": "Detection log is already associated."},
        401: {"description": "Authentication required."},
        403: {"description": "Role cannot submit reports under the proposed policy."},
        503: {"description": "Report service unavailable."},
        500: {"description": "Unexpected sanitized server error."},
    },
)
def create_report(
    payload: ReportCreate,
    response: Response,
    current_user: PublicUser = Depends(require_roles("student")),
    session: Session = Depends(auth_database_session),
) -> ReportRead:
    try:
        if session.get(Location, payload.location_id) is None:
            raise HTTPException(status_code=400, detail="Location is invalid.")
        detection_log = None
        if payload.detection_log_id is not None:
            detection_log = session.scalar(
                select(DetectionLog)
                .where(
                    DetectionLog.id == payload.detection_log_id,
                    DetectionLog.user_id == current_user.id,
                )
                .with_for_update()
            )
            if detection_log is None:
                raise HTTPException(status_code=404, detail="Detection log not found.")
            if detection_log.report_id is not None:
                raise HTTPException(status_code=409, detail="Detection log is already associated.")
        report = Report(
            user_id=current_user.id,
            location_id=payload.location_id,
            title=payload.title,
            description=payload.description,
            category=payload.category,
            status="pending",
        )
        session.add(report)
        session.flush()
        if detection_log is not None:
            detection_log.report_id = report.id
        session.add(
            ReportHistory(
                report_id=report.id,
                changed_by=current_user.id,
                previous_status=None,
                status="pending",
            )
        )
        session.commit()
        session.refresh(report)
    except HTTPException:
        session.rollback()
        raise
    except SQLAlchemyError as exc:
        raise _unavailable(session, exc) from exc
    response.headers["Location"] = f"/api/v1/reports/{report.id}"
    return ReportRead.model_validate(report)


@router.get(
    "/groups",
    response_model=ReportLocationGroupPage,
    summary="List administrator report groups by location and category",
    operation_id="list_report_groups",
    description=(
        "Administrator-only paginated location summaries. Location IDs define groups; "
        "category counts include all matching reports, while bounded individual report pages "
        "are loaded per location/category."
    ),
    responses={
        400: {"description": "Invalid filters or pagination."},
        401: {"description": "Authentication required."},
        403: {"description": "Administrator role required."},
        503: {"description": "Report service unavailable."},
    },
)
def list_report_groups(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
    search: Annotated[str | None, Query(max_length=2000)] = None,
    status: ReportStatus | None = None,
    category: ReportCategoryFilter | None = None,
    location_id: Annotated[int | None, Query(gt=0)] = None,
    current_user: PublicUser = Depends(require_roles("admin")),
    session: Session = Depends(auth_database_session),
) -> ReportLocationGroupPage:
    filters = []
    if status is not None:
        filters.append(Report.status == status)
    if category is not None:
        filters.append(Report.category == category)
    if location_id is not None:
        filters.append(Report.location_id == location_id)
    filters.extend(_report_search_filters(search))

    try:
        matched_locations = (
            select(Report.location_id.label("location_id"))
            .where(*filters)
            .group_by(Report.location_id)
            .subquery()
        )
        total_groups = session.scalar(select(func.count()).select_from(matched_locations)) or 0
        total_reports = (
            session.scalar(select(func.count()).select_from(Report).where(*filters)) or 0
        )
        total_pages = ceil(total_groups / page_size) if total_groups else 0
        if page > total_pages:
            locations = []
        else:
            locations = session.execute(
                select(Location.id, Location.building, Location.room)
                .join(matched_locations, matched_locations.c.location_id == Location.id)
                .order_by(Location.building.asc(), Location.room.asc(), Location.id.asc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()

        location_ids = [row.id for row in locations]
        counts = {}
        if location_ids:
            rows = session.execute(
                select(Report.location_id, Report.category, func.count(Report.id))
                .where(*filters, Report.location_id.in_(location_ids))
                .group_by(Report.location_id, Report.category)
            ).all()
            for location_id, category_value, count in rows:
                counts.setdefault(location_id, {})[category_value] = count

        groups = []
        category_order = {value: index for index, value in enumerate(REPORT_CATEGORY_ORDER)}
        for location in locations:
            category_counts = counts.get(location.id, {})
            categories = sorted(category_counts, key=lambda value: category_order[value])
            groups.append(
                ReportLocationGroup(
                    location_id=location.id,
                    building=location.building,
                    room=location.room,
                    report_count=sum(category_counts.values()),
                    categories=[
                        {"category": value, "report_count": category_counts[value]}
                        for value in categories
                    ],
                )
            )
    except SQLAlchemyError as exc:
        raise _unavailable(session, exc) from exc

    return ReportLocationGroupPage(
        items=groups,
        page=page,
        page_size=page_size,
        total=total_groups,
        total_reports=total_reports,
        total_pages=total_pages,
    )


@router.get(
    "/groups/{location_id}/categories/{category}",
    response_model=AdminGroupedReportPage,
    summary="List one location/category report page",
    operation_id="list_location_category_reports",
    description=(
        "Administrator-only bounded report page. Reporter names are included only here; "
        "report descriptions and detection-log data are omitted."
    ),
    responses={
        400: {"description": "Invalid filters or pagination."},
        401: {"description": "Authentication required."},
        403: {"description": "Administrator role required."},
        503: {"description": "Report service unavailable."},
    },
)
def list_location_category_reports(
    location_id: Annotated[int, Path(gt=0)],
    category: ReportCategoryFilter,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
    search: Annotated[str | None, Query(max_length=2000)] = None,
    status: ReportStatus | None = None,
    sort_by: ReportSortField = "created_at",
    sort_order: SortOrder = "desc",
    current_user: PublicUser = Depends(require_roles("admin")),
    session: Session = Depends(auth_database_session),
) -> AdminGroupedReportPage:
    filters = [Report.location_id == location_id, Report.category == category]
    if status is not None:
        filters.append(Report.status == status)
    filters.extend(_report_search_filters(search))
    try:
        total = session.scalar(select(func.count()).select_from(Report).where(*filters)) or 0
        total_pages = ceil(total / page_size) if total else 0
        rows = []
        if page <= total_pages:
            sort_column = getattr(Report, sort_by)
            ordered = sort_column.asc() if sort_order == "asc" else sort_column.desc()
            tie_breaker = Report.id.asc() if sort_order == "asc" else Report.id.desc()
            rows = session.execute(
                select(Report, User.name)
                .join(User, User.id == Report.user_id)
                .where(*filters)
                .order_by(ordered, tie_breaker)
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()
    except SQLAlchemyError as exc:
        raise _unavailable(session, exc) from exc

    return AdminGroupedReportPage(
        items=[
            AdminGroupedReportRead(
                id=report.id,
                user_id=report.user_id,
                reporter_name=reporter_name,
                location_id=report.location_id,
                category=report.category,
                title=report.title,
                status=report.status,
                created_at=report.created_at,
                updated_at=report.updated_at,
            )
            for report, reporter_name in rows
        ],
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total_pages,
    )


@router.get(
    "/{id}",
    response_model=ReportRead,
    summary="Get a report",
    operation_id="get_report",
    description="The report owner or an administrator may read a report. Student access to another user's report is concealed as not found.",
    responses={
        400: {"description": "Invalid report identifier."},
        401: {"description": "Authentication required."},
        404: {"description": "Report not found or inaccessible."},
        503: {"description": "Report service unavailable."},
        500: {"description": "Unexpected sanitized server error."},
    },
)
def get_report(
    report_id: Annotated[int, Path(alias="id", gt=0)],
    current_user: PublicUser = Depends(get_current_user),
    session: Session = Depends(auth_database_session),
) -> ReportRead:
    try:
        report = _accessible_report(session, report_id, current_user)
        return ReportRead.model_validate(report)
    except SQLAlchemyError as exc:
        raise _unavailable(session, exc) from exc


@router.patch(
    "/{id}",
    response_model=ReportRead,
    summary="Update a report",
    operation_id="edit_report",
    description="The owner or an administrator may update report content and location. Students may edit only their own pending reports; administrator edits do not change status. Inaccessible reports return 404.",
    responses={
        400: {"description": "Invalid report fields."},
        401: {"description": "Authentication required."},
        404: {"description": "Report not found or inaccessible."},
        409: {"description": "Student reports can only be edited while pending."},
        503: {"description": "Report service unavailable."},
        500: {"description": "Unexpected sanitized server error."},
    },
)
def update_report(
    report_id: Annotated[int, Path(alias="id", gt=0)],
    payload: ReportUpdate,
    current_user: PublicUser = Depends(get_current_user),
    session: Session = Depends(auth_database_session),
) -> ReportRead:
    try:
        report = _accessible_report(session, report_id, current_user, for_update=True)
        if current_user.role == "student" and report.status != "pending":
            raise HTTPException(status_code=409, detail="Report is no longer editable.")
        values = payload.model_dump(exclude_unset=True)
        location_id = values.get("location_id")
        if location_id is not None and session.get(Location, location_id) is None:
            raise HTTPException(status_code=400, detail="Location is invalid.")
        for field, value in values.items():
            setattr(report, field, value)
        session.commit()
        session.refresh(report)
        return ReportRead.model_validate(report)
    except HTTPException:
        session.rollback()
        raise
    except SQLAlchemyError as exc:
        raise _unavailable(session, exc) from exc


_ALLOWED_STATUS_TRANSITIONS = {
    "pending": {"in_progress"},
    "in_progress": {"pending", "resolved"},
    "resolved": {"in_progress"},
}


@router.patch(
    "/{id}/status",
    response_model=ReportRead,
    summary="Change report status",
    operation_id="change_status",
    description="Administrator only. Status changes and history entries are atomic; requesting the current status is a no-op.",
    responses={
        400: {"description": "Invalid status value."},
        401: {"description": "Authentication required."},
        403: {"description": "Administrator role required."},
        404: {"description": "Report not found."},
        422: {"description": "Invalid status transition."},
        500: {"description": "Unexpected sanitized server error."},
        503: {"description": "Report service unavailable."},
    },
)
def change_status(
    report_id: Annotated[int, Path(alias="id", gt=0)],
    payload: StatusChange,
    current_user: PublicUser = Depends(require_roles("admin")),
    session: Session = Depends(auth_database_session),
) -> ReportRead:
    try:
        report = _accessible_report(session, report_id, current_user, for_update=True)
        previous_status = report.status
        if payload.status == previous_status:
            return ReportRead.model_validate(report)
        if payload.status not in _ALLOWED_STATUS_TRANSITIONS.get(previous_status, set()):
            raise HTTPException(status_code=422, detail="Invalid report status transition.")

        report.status = payload.status
        session.add(
            ReportHistory(
                report_id=report.id,
                changed_by=current_user.id,
                previous_status=previous_status,
                status=payload.status,
            )
        )
        session.commit()
        session.refresh(report)
        return ReportRead.model_validate(report)
    except HTTPException:
        session.rollback()
        raise
    except SQLAlchemyError as exc:
        raise _unavailable(session, exc) from exc


@router.get(
    "/{id}/history",
    response_model=HistoryList,
    summary="Get report status history",
    operation_id="report_history",
    description="The report owner or an administrator may read the ordered status history. Staff identity fields are not exposed.",
    responses={
        400: {"description": "Invalid report identifier."},
        401: {"description": "Authentication required."},
        404: {"description": "Report not found or inaccessible."},
        500: {"description": "Unexpected sanitized server error."},
        503: {"description": "Report service unavailable."},
    },
)
def report_history(
    report_id: Annotated[int, Path(alias="id", gt=0)],
    current_user: PublicUser = Depends(get_current_user),
    session: Session = Depends(auth_database_session),
) -> HistoryList:
    try:
        report = _accessible_report(session, report_id, current_user)
        entries = session.scalars(
            select(ReportHistory)
            .where(ReportHistory.report_id == report.id)
            .order_by(ReportHistory.timestamp.asc(), ReportHistory.id.asc())
        ).all()
        return HistoryList(items=[History.model_validate(entry) for entry in entries])
    except SQLAlchemyError as exc:
        raise _unavailable(session, exc) from exc
