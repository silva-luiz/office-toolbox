"""Regional (state and city) holidays. National holidays are computed in code."""

from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from toolbox_api.db import Base


class RegionalHoliday(Base):
    __tablename__ = "regional_holidays"
    __table_args__ = (
        CheckConstraint("scope IN ('state', 'city')", name="ck_regional_holidays_scope"),
        CheckConstraint(
            "scope = 'state' OR city IS NOT NULL", name="ck_regional_holidays_city_required"
        ),
        CheckConstraint("month BETWEEN 1 AND 12", name="ck_regional_holidays_month"),
        CheckConstraint("day BETWEEN 1 AND 31", name="ck_regional_holidays_day"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    scope: Mapped[str] = mapped_column(String(5))
    uf: Mapped[str] = mapped_column(String(2), index=True)
    city: Mapped[str | None] = mapped_column(String(120))
    month: Mapped[int]
    day: Mapped[int]
    year: Mapped[int | None]
    name: Mapped[str] = mapped_column(String(200))
    source: Mapped[str | None] = mapped_column(String(500))
