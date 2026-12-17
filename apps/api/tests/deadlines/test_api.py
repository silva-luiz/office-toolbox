from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from toolbox_api.config import Settings, get_settings
from toolbox_api.db import get_session
from toolbox_api.main import create_app
from toolbox_api.registry import discover_tools
from toolbox_api.tools.deadlines.models import RegionalHoliday

TOKEN = "s3cret-token"


def make_client(session: Session, admin_token: str = TOKEN) -> TestClient:
    app = create_app(discover_tools())
    app.dependency_overrides[get_session] = lambda: session
    app.dependency_overrides[get_settings] = lambda: Settings(admin_token=admin_token)
    return TestClient(app)


@pytest.fixture
def api(session: Session) -> TestClient:
    return make_client(session)


def calculate(api: TestClient, **overrides: Any) -> Any:
    body = {"start_date": "2026-07-08", "days": 1, "mode": "business", "uf": "SP"}
    return api.post("/api/tools/prazos/calculate", json={**body, **overrides})


def test_calculate_business(api: TestClient, session: Session) -> None:
    session.add(
        RegionalHoliday(scope="state", uf="SP", month=7, day=9, name="Revolução Constitucionalista")
    )
    session.flush()

    response = calculate(api)

    assert response.status_code == 200
    assert response.json() == {
        "end_date": "2026-07-10",
        "skipped": [{"date": "2026-07-09", "reason": "Revolução Constitucionalista"}],
    }


def test_calculate_with_city_holiday(api: TestClient) -> None:
    created = api.post(
        "/api/admin/prazos/holidays",
        headers={"X-Admin-Token": TOKEN},
        json={"uf": "SP", "city": "Campinas", "month": 7, "day": 9, "name": "Feriado local"},
    )
    assert created.status_code == 201

    with_city = calculate(api, uf="sp", city="campinas")
    without_city = calculate(api)

    assert with_city.json()["end_date"] == "2026-07-10"
    assert without_city.json()["end_date"] == "2026-07-09"


@pytest.mark.parametrize(
    "overrides",
    [
        {"days": 0},
        {"days": 3651},
        {"uf": "XX"},
        {"start_date": "2026-13-01"},
        {"mode": "weekly"},
    ],
)
def test_invalid_inputs_return_422(api: TestClient, overrides: dict[str, Any]) -> None:
    response = calculate(api, **overrides)

    assert response.status_code == 422
    assert response.json()["detail"]


def test_tools_list_includes_prazos(api: TestClient) -> None:
    slugs = [tool["slug"] for tool in api.get("/api/tools").json()]

    assert "prazos" in slugs


def test_admin_requires_token(session: Session) -> None:
    api = make_client(session)
    url = "/api/admin/prazos/holidays?uf=SP"

    assert api.get(url).status_code == 401
    assert api.get(url, headers={"X-Admin-Token": "wrong"}).status_code == 401
    assert make_client(session, admin_token="").get(url).status_code == 503


def test_admin_add_list_delete_city_holiday(api: TestClient) -> None:
    headers = {"X-Admin-Token": TOKEN}
    created = api.post(
        "/api/admin/prazos/holidays",
        headers=headers,
        json={"uf": "SP", "city": "São Paulo", "month": 1, "day": 25, "name": "Aniversário"},
    ).json()

    listed = api.get("/api/admin/prazos/holidays?uf=SP&city=sao paulo", headers=headers).json()
    assert listed == [
        {
            "id": created["id"],
            "scope": "city",
            "uf": "SP",
            "city": "sao paulo",
            "month": 1,
            "day": 25,
            "year": None,
            "name": "Aniversário",
        }
    ]

    deleted = api.delete(f"/api/admin/prazos/holidays/{created['id']}", headers=headers)
    assert deleted.status_code == 204
    assert api.get("/api/admin/prazos/holidays?uf=SP&city=sao paulo", headers=headers).json() == []


def test_admin_invalid_date_returns_422(api: TestClient) -> None:
    response = api.post(
        "/api/admin/prazos/holidays",
        headers={"X-Admin-Token": TOKEN},
        json={"uf": "SP", "city": "Campinas", "month": 4, "day": 31, "name": "X"},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Data inválida: 31/04"


def test_admin_delete_missing_returns_404(api: TestClient) -> None:
    response = api.delete("/api/admin/prazos/holidays/999999", headers={"X-Admin-Token": TOKEN})

    assert response.status_code == 404
