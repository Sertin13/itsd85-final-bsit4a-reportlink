from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, PositiveInt

try:
    from shared_nlp.similarity import ReportText, SimilarityCandidate, rank_candidates
except ModuleNotFoundError:  # Local test imports use the backend package directly.
    from app.nlp.similarity import ReportText, SimilarityCandidate, rank_candidates


class QueryText(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1, max_length=2000)


class CandidateText(QueryText):
    report_id: PositiveInt
    location_id: PositiveInt
    status: str


class SimilarityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: QueryText
    location_id: PositiveInt
    threshold: float = Field(ge=0.0, le=1.0)
    candidates: list[CandidateText] = Field(max_length=100)


class SimilarityMatch(BaseModel):
    report_id: PositiveInt
    similarity: float = Field(ge=0.0, le=1.0)


class SimilarityResponse(BaseModel):
    candidates: list[SimilarityMatch] = Field(max_length=5)


def create_nlp_app() -> FastAPI:
    application = FastAPI(
        title="ReportLink Private NLP Service",
        version="development",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @application.post("/internal/similarity", response_model=SimilarityResponse)
    def similarity(payload: SimilarityRequest) -> SimilarityResponse:
        try:
            results = rank_candidates(
                ReportText(title=payload.query.title, description=payload.query.description),
                [
                    SimilarityCandidate(
                        report_id=item.report_id,
                        location_id=item.location_id,
                        status=item.status,
                        title=item.title,
                        description=item.description,
                    )
                    for item in payload.candidates
                ],
                location_id=payload.location_id,
                threshold=payload.threshold,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid similarity request.") from exc
        return SimilarityResponse(
            candidates=[
                SimilarityMatch(report_id=item.report_id, similarity=item.similarity)
                for item in results
            ]
        )

    return application


app = create_nlp_app()
