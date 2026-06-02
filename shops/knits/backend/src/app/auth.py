from fastapi import HTTPException, Header
from app.config import settings


def verify_admin(x_admin_token: str = Header(default="")) -> None:
    """FastAPI dependency — raises 401 if token is missing or wrong."""
    if not settings.admin_token or x_admin_token != settings.admin_token:
        raise HTTPException(status_code=401, detail="Unauthorized")
