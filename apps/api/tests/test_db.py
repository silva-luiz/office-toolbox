from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from toolbox_api.db import get_session
from toolbox_api.main import create_app
from toolbox_api.tools.deadlines.models import RegionalHoliday


def test_insert_and_read_state_holiday(session: Session) -> None:
    session.add(
        RegionalHoliday(scope="state", uf="SP", month=7, day=9, name="Revolução Constitucionalista")
    )
    session.flush()

    holiday = session.scalars(select(RegionalHoliday).where(RegionalHoliday.uf == "SP")).one()
    assert (holiday.month, holiday.day, holiday.city, holiday.year) == (7, 9, None, None)
    assert holiday.name == "Revolução Constitucionalista"


def test_city_scope_requires_city(session: Session) -> None:
    session.add(RegionalHoliday(scope="city", uf="SP", city=None, month=1, day=25, name="X"))

    with pytest.raises(IntegrityError):
        session.flush()


def test_health_reports_database(client: TestClient) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


class _BrokenSession:
    def execute(self, *args: Any, **kwargs: Any) -> None:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))


def test_health_degraded_when_db_down() -> None:
    app = create_app([])
    app.dependency_overrides[get_session] = lambda: _BrokenSession()

    response = TestClient(app).get("/api/health")

    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "unavailable"}
