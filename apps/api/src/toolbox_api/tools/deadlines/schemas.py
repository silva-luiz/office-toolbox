"""Request and response bodies of the deadline tool."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from toolbox_api.tools.deadlines.repository import UFS


def _validate_uf(value: str) -> str:
    normalized = value.strip().upper()
    if normalized not in UFS:
        raise ValueError("UF inválida")
    return normalized


class CalculateRequest(BaseModel):
    start_date: date
    days: int = Field(ge=1, le=3650)
    mode: Literal["business", "calendar"]
    uf: str
    city: str | None = Field(default=None, max_length=120)
    include_start: bool = False
    include_optional: bool = True

    _uf = field_validator("uf")(_validate_uf)


class SkippedDayOut(BaseModel):
    date: date
    reason: str


class CalculateResponse(BaseModel):
    end_date: date
    skipped: list[SkippedDayOut]


class HolidayIn(BaseModel):
    uf: str
    city: str = Field(max_length=120)
    month: int = Field(ge=1, le=12)
    day: int = Field(ge=1, le=31)
    year: int | None = Field(default=None, ge=1900, le=2200)
    name: str = Field(max_length=200)

    _uf = field_validator("uf")(_validate_uf)


class HolidayOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scope: str
    uf: str
    city: str | None
    month: int
    day: int
    year: int | None
    name: str
