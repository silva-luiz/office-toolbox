"""FastAPI application factory."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toolbox_api.config import get_settings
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

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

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
