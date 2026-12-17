"""Data access for regional holidays, and the holiday source used by the calculator."""

from collections.abc import Callable
from datetime import date

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from toolbox_api.tools.deadlines.holidays import national_holidays
from toolbox_api.tools.deadlines.models import RegionalHoliday
from toolbox_api.tools.deadlines.text import normalize_city

UFS: frozenset[str] = frozenset(
    "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
)


def _normalize_uf(uf: str) -> str:
    normalized = uf.strip().upper()
    if normalized not in UFS:
        raise ValueError(f"UF inválida: {uf!r}")
    return normalized


def list_regional(session: Session, uf: str, city: str | None) -> list[RegionalHoliday]:
    """State holidays of ``uf`` plus the holidays registered for ``city`` (if given)."""
    scope_filter = RegionalHoliday.scope == "state"
    if city is not None and normalize_city(city):
        scope_filter = or_(
            scope_filter,
            (RegionalHoliday.scope == "city") & (RegionalHoliday.city == normalize_city(city)),
        )
    query = (
        select(RegionalHoliday)
        .where(RegionalHoliday.uf == _normalize_uf(uf), scope_filter)
        .order_by(RegionalHoliday.month, RegionalHoliday.day, RegionalHoliday.id)
    )
    return list(session.scalars(query))


def add_city_holiday(
    session: Session, uf: str, city: str, month: int, day: int, name: str, year: int | None
) -> RegionalHoliday:
    try:
        # Recurring holidays are checked against a leap year, so 29/02 is accepted.
        date(year if year is not None else 2000, month, day)
    except ValueError:
        when = f"{day:02d}/{month:02d}" + (f"/{year}" if year is not None else "")
        raise ValueError(f"Data inválida: {when}") from None
    if not normalize_city(city):
        raise ValueError("Informe a cidade")
    if not name.strip():
        raise ValueError("Informe o nome do feriado")

    holiday = RegionalHoliday(
        scope="city",
        uf=_normalize_uf(uf),
        city=normalize_city(city),
        month=month,
        day=day,
        year=year,
        name=name.strip(),
    )
    session.add(holiday)
    session.flush()
    return holiday


def delete_holiday(session: Session, holiday_id: int) -> bool:
    """Delete a city holiday. State holidays come from seed data and cannot be deleted."""
    holiday = session.get(RegionalHoliday, holiday_id)
    if holiday is None or holiday.scope != "city":
        return False
    session.delete(holiday)
    session.flush()
    return True


def holidays_for_year_factory(
    session: Session, uf: str, city: str | None, include_optional: bool
) -> Callable[[int], dict[date, str]]:
    """Holiday source for the calculator: national + regional holidays of a given year.

    Regional rows are read once. On a date that is also a national holiday, the national
    name wins.
    """
    regional = list_regional(session, uf, city)

    def holidays_for_year(year: int) -> dict[date, str]:
        holidays: dict[date, str] = {}
        for holiday in regional:
            if holiday.year is not None and holiday.year != year:
                continue
            try:
                holidays[date(year, holiday.month, holiday.day)] = holiday.name
            except ValueError:  # 29/02 in a non-leap year
                continue
        holidays.update(national_holidays(year, include_optional))
        return holidays

    return holidays_for_year
