import types

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient

from toolbox_api import registry
from toolbox_api.main import create_app
from toolbox_api.registry import Tool, discover_tools


def test_discover_finds_tool() -> None:
    assert [t.slug for t in discover_tools("tests.fake_tools")] == ["echo"]


def test_duplicate_slugs_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    tool = Tool(slug="dup", name="A", description="", category="", icon="", router=APIRouter())
    modules = [types.SimpleNamespace(TOOL=tool), types.SimpleNamespace(TOOL=tool)]
    monkeypatch.setattr(registry, "_iter_tool_modules", lambda package: modules)

    with pytest.raises(ValueError, match="dup"):
        discover_tools("anything")


def test_tools_endpoint_lists_manifest() -> None:
    client = TestClient(create_app(discover_tools("tests.fake_tools")))

    assert client.get("/api/tools").json() == [
        {
            "slug": "echo",
            "name": "Echo",
            "description": "Returns a fixed payload.",
            "category": "Testes",
            "icon": "bug",
        }
    ]


def test_tool_router_mounted() -> None:
    client = TestClient(create_app(discover_tools("tests.fake_tools")))

    assert client.get("/api/tools/echo/").json() == {"echo": True}


def test_health() -> None:
    response = TestClient(create_app([])).get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
