"""
Load sensitive config from SSM Parameter Store.
Values are fetched once on cold start and cached for the lifetime of the container.
Falls back to environment variables for local development.
"""
import os
import boto3
from functools import lru_cache

_ssm = None

def _get_ssm():
    global _ssm
    if _ssm is None:
        _ssm = boto3.client("ssm", region_name=os.environ.get("AWS_REGION", "us-east-1"))
    return _ssm


def _fetch(path: str, env_fallback: str = "") -> str:
    """Read a SecureString parameter, falling back to an env var for local dev."""
    # Local dev: use env var if set
    val = os.environ.get(env_fallback, "") if env_fallback else ""
    if val:
        return val
    try:
        resp = _get_ssm().get_parameter(Name=path, WithDecryption=True)
        return resp["Parameter"]["Value"]
    except Exception as e:
        print(f"[secrets] Could not load {path}: {e}")
        return ""


@lru_cache(maxsize=None)
def get_admin_token() -> str:
    return _fetch("/knits/admin-token", "ADMIN_TOKEN")


@lru_cache(maxsize=None)
def get_stripe_secret_key() -> str:
    env = os.environ.get("STRIPE_ENV", "test")
    return _fetch(f"/knits/stripe/{env}/secret_key", "STRIPE_SECRET_KEY")


@lru_cache(maxsize=None)
def get_stripe_webhook_secret() -> str:
    env = os.environ.get("STRIPE_ENV", "test")
    return _fetch(f"/knits/stripe/{env}/webhook_secret", "STRIPE_WEBHOOK_SECRET")
