"""Deadline counting rules. Pure logic: holidays are injected, so no database is needed."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal

Mode = Literal["business", "calendar"]
HolidaysForYear = Callable[[int], Mapping[date, str]]

_ONE_DAY = timedelta(days=1)
_WEEKEND_NAMES = {5: "Sábado", 6: "Domingo"}


@dataclass(frozen=True)
class SkippedDay:
    day: date
    reason: str


@dataclass(frozen=True)
class DeadlineResult:
    end_date: date
    skipped: list[SkippedDay]


class _Calendar:
    """Answers "why is this day not a business day?", loading each year's holidays once."""

    def __init__(self, holidays_for_year: HolidaysForYear) -> None:
        self._holidays_for_year = holidays_for_year
        self._by_year: dict[int, Mapping[date, str]] = {}

    def non_business_reason(self, day: date) -> str | None:
        if day.weekday() in _WEEKEND_NAMES:
            return _WEEKEND_NAMES[day.weekday()]
        if day.year not in self._by_year:
            self._by_year[day.year] = self._holidays_for_year(day.year)
        return self._by_year[day.year].get(day)


def compute_deadline(
    start: date,
    days: int,
    mode: Mode,
    holidays_for_year: HolidaysForYear,
    include_start: bool = False,
) -> DeadlineResult:
    """Final date of a deadline of ``days`` days counted from ``start``.

    The start day only counts if ``include_start``. In business mode only business
    days count. In calendar mode every day counts, and an end on a non-business day
    moves forward to the next business day.
    """
    if days < 1:
        raise ValueError("days must be at least 1")

    calendar = _Calendar(holidays_for_year)
    skipped: list[SkippedDay] = []
    day = start if include_start else start + _ONE_DAY

    if mode == "calendar":
        day += timedelta(days=days - 1)
        while (reason := calendar.non_business_reason(day)) is not None:
            skipped.append(SkippedDay(day, reason))
            day += _ONE_DAY
        return DeadlineResult(day, skipped)

    counted = 0
    while True:
        reason = calendar.non_business_reason(day)
        if reason is None:
            counted += 1
            if counted == days:
                return DeadlineResult(day, skipped)
        else:
            skipped.append(SkippedDay(day, reason))
        day += _ONE_DAY
