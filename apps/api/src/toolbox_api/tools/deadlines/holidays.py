"""Brazilian national holidays, computed in code (no database needed)."""

from datetime import date, timedelta

# (month, day, name)
_FIXED: tuple[tuple[int, int, str], ...] = (
    (1, 1, "Confraternização Universal"),
    (4, 21, "Tiradentes"),
    (5, 1, "Dia do Trabalho"),
    (9, 7, "Independência do Brasil"),
    (10, 12, "Nossa Senhora Aparecida"),
    (11, 2, "Finados"),
    (11, 15, "Proclamação da República"),
    (12, 25, "Natal"),
)

# National holiday since Lei 14.759/2023.
_CONSCIENCIA_NEGRA = "Dia Nacional de Zumbi e da Consciência Negra"
_CONSCIENCIA_NEGRA_SINCE = 2024

# Offsets in days from Easter Sunday.
_GOOD_FRIDAY = (-2, "Sexta-feira Santa")
# "Ponto facultativo": not a federal holiday by law, but most offices close.
_OPTIONAL = (
    (-48, "Carnaval (segunda-feira)"),
    (-47, "Carnaval (terça-feira)"),
    (60, "Corpus Christi"),
)


def easter_sunday(year: int) -> date:
    """Easter Sunday in the Gregorian calendar (anonymous Gregorian algorithm)."""
    a = year % 19  # position in the 19-year lunar (Metonic) cycle
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30  # days from 21 March to the Paschal full moon
    i, k = divmod(c, 4)
    weekday_shift = (32 + 2 * e + 2 * i - h - k) % 7  # days from full moon to Sunday
    m = (a + 11 * h + 22 * weekday_shift) // 451
    month, day = divmod(h + weekday_shift - 7 * m + 114, 31)
    return date(year, month, day + 1)


def national_holidays(year: int, include_optional: bool) -> dict[date, str]:
    """National holidays of ``year``, mapping each date to its name."""
    holidays = {date(year, month, day): name for month, day, name in _FIXED}
    if year >= _CONSCIENCIA_NEGRA_SINCE:
        holidays[date(year, 11, 20)] = _CONSCIENCIA_NEGRA

    easter = easter_sunday(year)
    movable = [_GOOD_FRIDAY, *(_OPTIONAL if include_optional else ())]
    for offset, name in movable:
        holidays[easter + timedelta(days=offset)] = name
    return holidays
