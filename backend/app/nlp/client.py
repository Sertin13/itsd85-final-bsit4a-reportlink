from dataclasses import dataclass

import httpx
from pydantic import BaseModel, ConfigDict, Field, PositiveInt, ValidationError


class CandidateInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report_id: PositiveInt
    title: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1, max_length=2000)
    location_id: PositiveInt
    status: str


class QueryInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1, max_length=2000)


class SimilarityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: QueryInput
    location_id: PositiveInt
    threshold: float = Field(ge=0.0, le=1.0)
    candidates: list[CandidateInput] = Field(max_length=100)


class SimilarityMatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report_id: PositiveInt
    similarity: float = Field(ge=0.0, le=1.0)


class SimilarityResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidates: list[SimilarityMatch] = Field(max_length=5)


@dataclass(frozen=True)
class NlpClientFailure(Exception):
    outcome: str


def calculate_similarity(
    client: httpx.Client, service_url: str, payload: SimilarityRequest
) -> SimilarityResponse:
    try:
        response = client.post(
            f"{service_url.rstrip('/')}/internal/similarity",
            json=payload.model_dump(),
        )
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise NlpClientFailure("timeout") from exc
    except httpx.HTTPError as exc:
        raise NlpClientFailure("unavailable") from exc

    try:
        return SimilarityResponse.model_validate(response.json())
    except (ValueError, ValidationError) as exc:
        raise NlpClientFailure("invalid_response") from exc
