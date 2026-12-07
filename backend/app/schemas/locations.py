from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

LocationSortField = Literal["building", "room", "created_at", "updated_at"]
SortOrder = Literal["asc", "desc"]


def _location_update_json_schema(schema: dict[str, Any]) -> None:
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


class LocationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    building: str = Field(min_length=1, max_length=150)
    room: str = Field(min_length=1, max_length=100)

    @field_validator("building", "room", mode="before")
    @classmethod
    def trim_location_text(cls, value):
        return value.strip() if isinstance(value, str) else value


class LocationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra=_location_update_json_schema)

    building: str | None = Field(default=None, min_length=1, max_length=150)
    room: str | None = Field(default=None, min_length=1, max_length=100)

    @field_validator("building", "room", mode="before")
    @classmethod
    def trim_location_text(cls, value):
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def require_at_least_one_non_null_change(self):
        if not self.model_fields_set:
            raise ValueError("at least one editable field is required")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("editable fields cannot be null")
        return self


class LocationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    building: str
    room: str
    created_at: datetime
    updated_at: datetime


class LocationPage(BaseModel):
    items: list[LocationRead]
    page: int
    page_size: int
    total: int
    total_pages: int
