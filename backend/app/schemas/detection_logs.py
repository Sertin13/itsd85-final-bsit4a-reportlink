from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DetectionLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    report_id: int | None
    input_reference: str
    output: list[dict[str, object]]
    score: float | None
    version: str
    threshold: float
    outcome: str
    processing_ms: float | None
    timestamp: datetime


class DetectionLogPage(BaseModel):
    items: list[DetectionLogRead]
    page: int
    page_size: int
    total: int
