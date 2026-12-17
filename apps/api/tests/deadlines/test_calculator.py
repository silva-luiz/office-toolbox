from datetime import date, timedelta

import pytest
from hypothesis import given
from hypothesis import strategies as st

from toolbox_api.tools.deadlines.calculator import SkippedDay, compute_deadline

STUB: dict[date, str] = {
    date(2026, 4, 3): "Sexta-feira Santa",
    date(2026, 4, 21): "Tiradentes",
    date(2026, 12, 25): "Natal",
    date(2027, 1, 1): "Confraternização Universal",
}


class RecordingHolidays:
    """Stub for ``holidays_for_year`` that records which years were asked for."""

    def __init__(self) -> None:
        self.years: list[int] = []

    def __call__(self, year: int) -> dict[date, str]:
        self.years.append(year)
        return {day: name for day, name in STUB.items() if day.year == year}


def test_business_days_skip_weekend() -> None:
    result = compute_deadline(date(2026, 3, 6), 5, "business", RecordingHolidays())

    assert result.end_date == date(2026, 3, 13)
    assert result.skipped == [
        SkippedDay(date(2026, 3, 7), "Sábado"),
        SkippedDay(date(2026, 3, 8), "Domingo"),
    ]


def test_business_days_skip_holiday() -> None:
    result = compute_deadline(date(2026, 4, 1), 3, "business", RecordingHolidays())

    assert result.end_date == date(2026, 4, 7)
    assert SkippedDay(date(2026, 4, 3), "Sexta-feira Santa") in result.skipped


def test_include_start_counts_start_day() -> None:
    result = compute_deadline(
        date(2026, 3, 9), 1, "business", RecordingHolidays(), include_start=True
    )

    assert result.end_date == date(2026, 3, 9)
    assert result.skipped == []


def test_include_start_on_weekend_does_not_count() -> None:
    result = compute_deadline(
        date(2026, 3, 7), 1, "business", RecordingHolidays(), include_start=True
    )

    assert result.end_date == date(2026, 3, 9)


def test_calendar_mode_rolls_forward() -> None:
    result = compute_deadline(date(2026, 3, 4), 3, "calendar", RecordingHolidays())

    assert result.end_date == date(2026, 3, 9)
    assert result.skipped == [
        SkippedDay(date(2026, 3, 7), "Sábado"),
        SkippedDay(date(2026, 3, 8), "Domingo"),
    ]


def test_calendar_mode_on_business_day_does_not_move() -> None:
    result = compute_deadline(date(2026, 3, 2), 3, "calendar", RecordingHolidays())

    assert result.end_date == date(2026, 3, 5)
    assert result.skipped == []


def test_crosses_year_boundary() -> None:
    holidays = RecordingHolidays()

    result = compute_deadline(date(2026, 12, 23), 6, "business", holidays)

    assert result.end_date == date(2027, 1, 4)
    assert [s.day for s in result.skipped] == [
        date(2026, 12, 25),
        date(2026, 12, 26),
        date(2026, 12, 27),
        date(2027, 1, 1),
        date(2027, 1, 2),
        date(2027, 1, 3),
    ]
    assert 2027 in holidays.years


def test_holidays_loaded_once_per_year() -> None:
    holidays = RecordingHolidays()

    compute_deadline(date(2026, 1, 5), 200, "business", holidays)

    assert sorted(holidays.years) == [2026]


@pytest.mark.parametrize("days", [0, -1])
def test_days_must_be_positive(days: int) -> None:
    with pytest.raises(ValueError):
        compute_deadline(date(2026, 3, 9), days, "business", RecordingHolidays())


@given(
    start=st.dates(min_value=date(2025, 1, 1), max_value=date(2027, 12, 31)),
    days=st.integers(min_value=1, max_value=60),
    include_start=st.booleans(),
)
def test_business_result_is_always_business_day(
    start: date, days: int, include_start: bool
) -> None:
    result = compute_deadline(start, days, "business", RecordingHolidays(), include_start)

    assert result.end_date.weekday() < 5
    assert result.end_date not in STUB
    assert result.end_date >= start
    assert result.end_date - start <= timedelta(days=days * 3 + 10)
