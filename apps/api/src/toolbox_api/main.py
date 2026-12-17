"""FastAPI application factory."""

from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from toolbox_api.config import get_settings
from toolbox_api.db import get_session
from toolbox_api.registry import Tool, discover_tools


def create_app(tools: list[Tool] | None = None) -> FastAPI:
    if tools is None:
        tools = discover_tools()

    app = FastAPI(title="Office Toolbox API")

    settings = get_settings()
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    @app.get("/api/health", response_model=None)
    def health(
        session: Annotated[Session, Depends(get_session)],
    ) -> dict[str, str] | JSONResponse:
        try:
            session.execute(text("SELECT 1"))
        except SQLAlchemyError:
            return JSONResponse(
                status_code=503, content={"status": "degraded", "database": "unavailable"}
            )
        return {"status": "ok", "database": "ok"}

    @app.get("/api/tools")
    def list_tools() -> list[dict[str, str]]:
        return [tool.manifest() for tool in tools]

    for tool in tools:
        app.include_router(tool.router, prefix=f"/api/tools/{tool.slug}", tags=[tool.slug])
        if tool.admin_router is not None:
            app.include_router(
                tool.admin_router, prefix=f"/api/admin/{tool.slug}", tags=[f"admin:{tool.slug}"]
            )

    return app


app = create_app()
