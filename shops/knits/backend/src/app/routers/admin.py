import base64
import time

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel

from app.auth import verify_admin
from app.config import settings
from app.db.dynamodb import get_product, update_product

router = APIRouter()


# ── Health check ──────────────────────────────────────────────────────────────

@router.get("/ping", dependencies=[Depends(verify_admin)])
def admin_ping():
    """Returns 200 if the admin token is valid, 401 otherwise."""
    return {"ok": True}


# ── Image upload ──────────────────────────────────────────────────────────────

class ImageUpload(BaseModel):
    content_type: str           # e.g. "image/jpeg" or "image/webp"
    data: str                   # base64-encoded bytes (no data-URI prefix)


_EXT_MAP = {
    "image/jpeg": "jpg",
    "image/jpg":  "jpg",
    "image/png":  "png",
    "image/webp": "webp",
    "image/gif":  "gif",
}

MAX_BYTES = 8 * 1024 * 1024   # 8 MB decoded limit


@router.post("/images/{product_id}", dependencies=[Depends(verify_admin)])
def upload_image(product_id: str, body: ImageUpload):
    """
    Upload a new photo for a product.
    Saves to S3 under images/products/ and appends the path to product.images.
    Returns the updated images list.
    """
    product = get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    # Decode and validate size
    try:
        raw = base64.b64decode(body.data)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid base64 data")

    if len(raw) > MAX_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Image too large ({len(raw) // 1024} KB). Maximum is {MAX_BYTES // 1024 // 1024} MB.",
        )

    ext = _EXT_MAP.get(body.content_type.lower(), "jpg")
    s3_key = f"images/products/{product_id}_{int(time.time())}.{ext}"

    s3 = boto3.client("s3", region_name=settings.aws_region)
    try:
        s3.put_object(
            Bucket=settings.images_bucket,
            Key=s3_key,
            Body=raw,
            ContentType=body.content_type,
            CacheControl="public, max-age=31536000, immutable",
        )
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=500, detail=f"S3 upload failed: {exc}")

    # Append new path to the product's image list
    images = list(product.get("images") or [])
    images.append(f"/{s3_key}")
    updated = update_product(product_id, {**product, "images": images})
    return {"images": updated.get("images", images)}


# ── Image removal ─────────────────────────────────────────────────────────────

@router.delete("/images/{product_id}/{index}", dependencies=[Depends(verify_admin)])
def remove_image(
    product_id: str,
    index: int = Path(..., ge=0),
):
    """
    Remove the photo at position `index` from a product's images list.
    Also deletes the object from S3 (best-effort; failure doesn't block the response).
    Returns the updated images list.
    """
    product = get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    images = list(product.get("images") or [])
    if index >= len(images):
        raise HTTPException(status_code=404, detail="Image index out of range")

    removed_path = images.pop(index)

    # Best-effort S3 delete (don't fail the request if it errors)
    s3_key = removed_path.lstrip("/")
    try:
        s3 = boto3.client("s3", region_name=settings.aws_region)
        s3.delete_object(Bucket=settings.images_bucket, Key=s3_key)
    except Exception:
        pass

    # Update color_images: shift indices > removed index, drop entries pointing at it
    color_images = dict(product.get("color_images") or {})
    new_color_images = {}
    for color, idx in color_images.items():
        if idx == index:
            pass  # drop — the image is gone
        elif idx > index:
            new_color_images[color] = idx - 1  # shift down
        else:
            new_color_images[color] = idx

    updated = update_product(
        product_id,
        {**product, "images": images, "color_images": new_color_images},
    )
    return {"images": updated.get("images", images)}
