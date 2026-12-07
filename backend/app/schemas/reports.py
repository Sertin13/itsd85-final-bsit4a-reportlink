from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, field_validator, model_validator

ReportStatus = Literal["pending", "in_progress", "resolved"]
ReportSortField = Literal["created_at", "updated_at", "title", "status"]
SortOrder = Literal["asc", "desc"]


def _report_update_json_schema(schema: dict[str, Any]) -> None:
    schema["minProperties"] = 1
    for property_schema in schema.get("properties", {}).values():
        choices = property_schema.get("anyOf")
        if not isinstance(choices, list):
            continue
        non_null_choices = [choice for choice in choices if choice.get("type") != "null"]
        if len(non_null_choices) == 1:
            metadata = {key: value for key, value in property_schema.items() if key != "anyOf"}
            property_schema.clear()
            property_schema.update(non_null_choices[0])
            property_schema.update(metadata)


class ReportCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=5, max_length=150)
    description: str = Field(min_length=10, max_length=2000)
    location_id: PositiveInt
    detection_log_id: PositiveInt | None = None

    @field_validator("title", "description", mode="before")
    @classmethod
    def trim_text(cls, value):
        return value.strip() if isinstance(value, str) else value


class ReportUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra=_report_update_json_schema)

    title: str | None = Field(default=None, min_length=5, max_length=150)
    description: str | None = Field(default=None, min_length=10, max_length=2000)
    location_id: PositiveInt | None = None

    @field_validator("title", "description", mode="before")
    @classmethod
    def trim_text(cls, value):
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def require_at_least_one_change(self):
        if not self.model_fields_set:
            raise ValueError("at least one editable field is required")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("editable fields cannot be null")
        return self


class StatusChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: ReportStatus


class History(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int
    previous_status: ReportStatus | None
    status: ReportStatus
    timestamp: datetime


class HistoryList(BaseModel):
    items: list[History]


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    location_id: int
    title: str
    description: str
    status: ReportStatus
    created_at: datetime
    updated_at: datetime


class ReportPage(BaseModel):
    items: list[ReportRead]
    page: int
    page_size: int
    total: int
    total_pages: int
