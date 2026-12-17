from datetime import date

import pytest
from sqlalchemy.orm import Session

from toolbox_api.tools.deadlines import repository
from toolbox_api.tools.deadlines.models import RegionalHoliday
from toolbox_api.tools.deadlines.text import normalize_city


def test_normalize_city() -> None:
    assert normalize_city("  São   Paulo ") == normalize_city("sao paulo") == "sao paulo"


def test_city_lookup_ignores_case_and_accents(session: Session) -> None:
    repository.add_city_holiday(
        session, "SP", "Campinas", 12, 8, "Nossa Senhora da Conceição", None
    )

    holidays = repository.list_regional(session, "sp", "CAMPINAS ")

    assert [h.name for h in holidays] == ["Nossa Senhora da Conceição"]


def test_list_regional_includes_state_and_only_that_city(session: Session) -> None:
    session.add(RegionalHoliday(scope="state", uf="SP", month=7, day=9, name="Revolução"))
    repository.add_city_holiday(session, "SP", "Campinas", 12, 8, "Conceição", None)
    repository.add_city_holiday(session, "SP", "Santos", 1, 26, "Fundação de Santos", None)
    repository.add_city_holiday(session, "RJ", "Niterói", 11, 22, "Fundação de Niterói", None)

    names = {h.name for h in repository.list_regional(session, "SP", "Campinas")}

    assert names == {"Revolução", "Conceição"}


def test_feb_29_skipped_in_non_leap_year(session: Session) -> None:
    repository.add_city_holiday(session, "SP", "Campinas", 2, 29, "Bissexto", None)
    # Without optional holidays: in 2028 Carnival Tuesday is 29/02 itself.
    for_year = repository.holidays_for_year_factory(session, "SP", "Campinas", False)

    assert all(d.month != 2 or d.day != 29 for d in for_year(2027))
    assert for_year(2028)[date(2028, 2, 29)] == "Bissexto"


def test_year_specific_holiday_only_that_year(session: Session) -> None:
    repository.add_city_holiday(session, "SP", "Campinas", 3, 10, "Evento", 2026)
    for_year = repository.holidays_for_year_factory(session, "SP", "Campinas", True)

    assert date(2026, 3, 10) in for_year(2026)
    assert date(2027, 3, 10) not in for_year(2027)


def test_factory_merges_national_and_national_name_wins(session: Session) -> None:
    session.add(RegionalHoliday(scope="state", uf="MG", month=4, day=21, name="Data Magna"))
    session.add(RegionalHoliday(scope="state", uf="MG", month=7, day=16, name="Feriado de MG"))
    for_year = repository.holidays_for_year_factory(session, "MG", None, False)

    holidays = for_year(2026)

    assert holidays[date(2026, 4, 21)] == "Tiradentes"
    assert holidays[date(2026, 7, 16)] == "Feriado de MG"
    assert holidays[date(2026, 12, 25)] == "Natal"
    assert date(2026, 2, 17) not in holidays  # Carnival only when optional


@pytest.mark.parametrize(
    ("uf", "month", "day"),
    [("SP", 4, 31), ("SP", 13, 1), ("XX", 1, 10)],
)
def test_invalid_holiday_rejected(session: Session, uf: str, month: int, day: int) -> None:
    with pytest.raises(ValueError):
        repository.add_city_holiday(session, uf, "Campinas", month, day, "X", None)


def test_blank_city_or_name_rejected(session: Session) -> None:
    with pytest.raises(ValueError):
        repository.add_city_holiday(session, "SP", "   ", 1, 10, "X", None)
    with pytest.raises(ValueError):
        repository.add_city_holiday(session, "SP", "Campinas", 1, 10, "  ", None)


def test_delete_city_holiday(session: Session) -> None:
    holiday = repository.add_city_holiday(session, "SP", "Campinas", 1, 10, "X", None)

    assert repository.delete_holiday(session, holiday.id) is True
    assert repository.list_regional(session, "SP", "Campinas") == []
    assert repository.delete_holiday(session, holiday.id) is False


def test_cannot_delete_state_holiday(session: Session) -> None:
    state = RegionalHoliday(scope="state", uf="SP", month=7, day=9, name="Revolução")
    session.add(state)
    session.flush()

    assert repository.delete_holiday(session, state.id) is False
    assert repository.list_regional(session, "SP", None) == [state]


def test_year_specific_holiday_must_exist_in_that_year(session: Session) -> None:
    # 29/02/2027 never happens: accepting it would store a holiday that silently never applies.
    with pytest.raises(ValueError, match="29/02/2027"):
        repository.add_city_holiday(session, "SP", "Campinas", 2, 29, "X", 2027)

    holiday = repository.add_city_holiday(session, "SP", "Campinas", 2, 29, "X", 2028)
    assert holiday.year == 2028
