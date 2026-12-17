from fastapi import APIRouter

from toolbox_api.registry import Tool

router = APIRouter()


@router.get("/")
def echo() -> dict[str, bool]:
    return {"echo": True}


TOOL = Tool(
    slug="echo",
    name="Echo",
    description="Returns a fixed payload.",
    category="Testes",
    icon="bug",
    router=router,
)
