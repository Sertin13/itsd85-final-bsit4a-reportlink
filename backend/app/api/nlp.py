from secrets import token_urlsafe
from time import perf_counter

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import auth_database_session, get_current_user
from app.models import DetectionLog, Location, Report
from app.nlp.client import (
    NlpClientFailure,
    SimilarityRequest,
    calculate_similarity,
)
from app.schemas.auth import PublicUser
from app.schemas.nlp import DuplicateCandidate, DuplicateCheckRequest, DuplicateCheckResponse

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"])
_ALGORITHM_VERSION = "tfidf-cosine-v1"
_UNRESOLVED = ("pending", "in_progress")


def _persist_log(
    session: Session,
    *,
    user_id: int,
    threshold: float,
    outcome: str,
    elapsed_ms: float,
    matches: list[dict[str, object]],
) -> DetectionLog:
    log = DetectionLog(
        user_id=user_id,
        input_reference=token_urlsafe(32),
        output=matches,
        score=max((float(item["similarity"]) for item in matches), default=None),
        version=_ALGORITHM_VERSION,
        threshold=threshold,
        outcome=outcome,
        processing_ms=max(0.0, elapsed_ms),
    )
    session.add(log)
    session.flush()
    return log


@router.post(
    "/duplicate-check",
    response_model=DuplicateCheckResponse,
    summary="Check for potential duplicate reports",
    operation_id="duplicate_check",
    description=(
        "Authenticated users receive advisory matches for unresolved reports at the selected "
        "location. NLP processing and linkable detection logging are disabled by default until "
        "the approved privacy/data-flow configuration is supplied. Other students' report "
        "titles are redacted. This operation never rejects or merges a report."
    ),
    responses={
        400: {"description": "Invalid request."},
        401: {"description": "Authentication required."},
        503: {"description": "Report or detection-log storage unavailable."},
    },
)
def duplicate_check(
    payload: DuplicateCheckRequest,
    request: Request,
    current_user: PublicUser = Depends(get_current_user),
    session: Session = Depends(auth_database_session),
) -> DuplicateCheckResponse:
    settings = request.app.state.settings
    threshold = settings.nlp_similarity_threshold
    if not settings.nlp_processing_enabled or threshold is None or not settings.nlp_service_url:
        return DuplicateCheckResponse(
            available=False,
            detection_log_id=None,
            message="Duplicate checking is unavailable.",
            candidates=[],
        )

    started = perf_counter()
    try:
        if session.get(Location, payload.location_id) is None:
            raise HTTPException(status_code=400, detail="Location is invalid.")
        candidates = session.scalars(
            select(Report)
            .where(Report.location_id == payload.location_id, Report.status.in_(_UNRESOLVED))
            .order_by(Report.id.asc())
            .limit(100)
        ).all()
        service_request = SimilarityRequest(
            query={"title": payload.title, "description": payload.description},
            location_id=payload.location_id,
            threshold=threshold,
            candidates=[
                {
                    "report_id": item.id,
                    "title": item.title,
                    "description": item.description,
                    "location_id": item.location_id,
                    "status": item.status,
                }
                for item in candidates
            ],
        )
        response = calculate_similarity(
            request.app.state.nlp_http_client, settings.nlp_service_url, service_request
        )
        candidate_by_id = {item.id: item for item in candidates}
        seen: set[int] = set()
        previous: tuple[float, int] | None = None
        matches = []
        for item in response.candidates:
            candidate = candidate_by_id.get(item.report_id)
            ordering = (-item.similarity, item.report_id)
            if (
                candidate is None
                or item.report_id in seen
                or item.similarity < threshold
                or (previous is not None and ordering < previous)
            ):
                raise NlpClientFailure("invalid_response")
            previous = ordering
            seen.add(item.report_id)
            matches.append({"report_id": item.report_id, "similarity": item.similarity})
        log = _persist_log(
            session,
            user_id=current_user.id,
            threshold=threshold,
            outcome="success",
            elapsed_ms=(perf_counter() - started) * 1000,
            matches=matches,
        )
        session.commit()
        response_candidates = [
            DuplicateCandidate(
                report_id=item.report_id,
                title=(
                    candidate_by_id[item.report_id].title
                    if candidate_by_id[item.report_id].user_id == current_user.id
                    else "Potentially similar report"
                ),
                status=candidate_by_id[item.report_id].status,
                similarity=item.similarity,
            )
            for item in response.candidates
        ]
        return DuplicateCheckResponse(
            available=True,
            detection_log_id=log.id,
            message="Duplicate suggestions are advisory; report submission remains available.",
            candidates=response_candidates,
        )
    except HTTPException:
        session.rollback()
        raise
    except NlpClientFailure as exc:
        try:
            log = _persist_log(
                session,
                user_id=current_user.id,
                threshold=threshold,
                outcome=exc.outcome,
                elapsed_ms=(perf_counter() - started) * 1000,
                matches=[],
            )
            session.commit()
        except SQLAlchemyError as db_exc:
            session.rollback()
            raise HTTPException(
                status_code=503, detail="Detection-log service unavailable."
            ) from db_exc
        return DuplicateCheckResponse(
            available=False,
            detection_log_id=log.id,
            message="Duplicate checking is unavailable; report submission remains available.",
            candidates=[],
        )
    except SQLAlchemyError as exc:
        session.rollback()
        raise HTTPException(status_code=503, detail="Report service unavailable.") from exc
