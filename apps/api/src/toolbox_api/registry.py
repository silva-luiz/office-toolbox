"""Tool plug-in registry.

Every direct sub-package of the tools package exports a module-level ``TOOL``.
The app discovers them at startup, so adding a tool never touches the core.
"""

import importlib
import pkgutil
from collections.abc import Iterable
from dataclasses import dataclass
from types import ModuleType

from fastapi import APIRouter


@dataclass(frozen=True)
class Tool:
    slug: str
    name: str
    description: str
    category: str
    icon: str
    router: APIRouter
    admin_router: APIRouter | None = None

    def manifest(self) -> dict[str, str]:
        """Public description of the tool, as listed by ``GET /api/tools``."""
        return {
            "slug": self.slug,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "icon": self.icon,
        }


def _iter_tool_modules(package: str) -> Iterable[ModuleType]:
    root = importlib.import_module(package)
    for info in pkgutil.iter_modules(root.__path__):
        if info.ispkg:
            yield importlib.import_module(f"{package}.{info.name}")


def discover_tools(package: str = "toolbox_api.tools") -> list[Tool]:
    """Collect the ``TOOL`` of every sub-package that has one, sorted by slug."""
    tools: dict[str, Tool] = {}
    for module in _iter_tool_modules(package):
        tool: Tool | None = getattr(module, "TOOL", None)
        if tool is None:
            continue
        if tool.slug in tools:
            raise ValueError(f"Duplicate tool slug: {tool.slug!r}")
        tools[tool.slug] = tool
    return [tools[slug] for slug in sorted(tools)]
