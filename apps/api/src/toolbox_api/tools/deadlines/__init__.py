"""Deadline calculator tool ("Calculadora de prazos")."""

from toolbox_api.registry import Tool
from toolbox_api.tools.deadlines.router import admin_router, router

TOOL = Tool(
    slug="prazos",
    name="Calculadora de prazos",
    description=(
        "Descubra a data final de um prazo em dias úteis ou corridos, considerando feriados."
    ),
    category="Datas",
    icon="calendar",
    router=router,
    admin_router=admin_router,
)
