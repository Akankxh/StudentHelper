import secrets
from typing import Annotated
from fastapi import Depends, Header, HTTPException, Request
from app.config import Settings, get_settings
from app.repository import Repository

def get_repo(request: Request) -> Repository:
    return request.app.state.repo

Repo = Annotated[Repository, Depends(get_repo)]

def require_admin(
    settings: Annotated[Settings, Depends(get_settings)],
    x_admin_key: Annotated[str, Header()] = "",
) -> None:
    key = settings.admin_key.get_secret_value()
    if not key or not secrets.compare_digest(x_admin_key.encode(), key.encode()):
        raise HTTPException(401, "Invalid admin key")
