from datetime import date

import pytest
from hypothesis import given
from hypothesis import strategies as st

from toolbox_api.tools.deadlines.holidays import easter_sunday, national_holidays

OPTIONAL_2026 = [date(2026, 2, 16), date(2026, 2, 17), date(2026, 6, 4)]


@pytest.mark.parametrize(
    ("year", "expected"),
    [
        (2024, date(2024, 3, 31)),
        (2025, date(2025, 4, 20)),
        (2026, date(2026, 4, 5)),
        (2027, date(2027, 3, 28)),
        (2038, date(2038, 4, 25)),
    ],
)
def test_easter_known_years(year: int, expected: date) -> None:
    assert easter_sunday(year) == expected


@given(st.integers(min_value=1900, max_value=2200))
def test_easter_always_sunday(year: int) -> None:
    assert easter_sunday(year).weekday() == 6


def test_2026_with_optional() -> None:
    holidays = national_holidays(2026, include_optional=True)

    for day in [*OPTIONAL_2026, date(2026, 4, 3), date(2026, 11, 20)]:
        assert day in holidays
    assert holidays[date(2026, 4, 3)] == "Sexta-feira Santa"
    assert len(holidays) == 13


def test_without_optional_excludes_carnival_and_corpus() -> None:
    holidays = national_holidays(2026, include_optional=False)

    assert len(holidays) == 10
    assert not any(day in holidays for day in OPTIONAL_2026)


def test_consciencia_negra_only_from_2024() -> None:
    assert date(2023, 11, 20) not in national_holidays(2023, include_optional=True)
    assert date(2024, 11, 20) in national_holidays(2024, include_optional=True)
