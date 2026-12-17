"""Admin protection: a single shared token sent in the X-Admin-Token header."""

import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from toolbox_api.config import Settings, get_settings


def require_admin(
    settings: Annotated[Settings, Depends(get_settings)],
    x_admin_token: Annotated[str | None, Header()] = None,
) -> None:
    if not settings.admin_token:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, detail="Admin desativado")
    if x_admin_token is None or not secrets.compare_digest(
        x_admin_token.encode(), settings.admin_token.encode()
    ):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Token de admin inválido")
