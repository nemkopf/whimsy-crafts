from fastapi import HTTPException, Header
from app.secrets import get_admin_token


def verify_admin(x_admin_token: str = Header(default="")) -> None:
    """FastAPI dependency — raises 401 if token is missing or wrong."""
    token = get_admin_token()
    if not token or x_admin_token != token:
        raise HTTPException(status_code=401, detail="Unauthorized")
