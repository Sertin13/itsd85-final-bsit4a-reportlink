from pydantic import BaseModel, ConfigDict, Field, PositiveInt, field_validator


class DuplicateCheckRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=5, max_length=150)
    description: str = Field(min_length=10, max_length=2000)
    location_id: PositiveInt

    @field_validator("title", "description", mode="before")
    @classmethod
    def trim_text(cls, value):
        return value.strip() if isinstance(value, str) else value


class DuplicateCandidate(BaseModel):
    report_id: PositiveInt
    title: str
    status: str
    similarity: float = Field(ge=0.0, le=1.0)


class DuplicateCheckResponse(BaseModel):
    available: bool
    detection_log_id: int | None
    message: str
    candidates: list[DuplicateCandidate] = Field(max_length=5)
