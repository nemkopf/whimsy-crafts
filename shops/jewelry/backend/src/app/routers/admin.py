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


@router.get("/ping", dependencies=[Depends(verify_admin)])
def admin_ping():
    return {"ok": True}


class ImageUpload(BaseModel):
    content_type: str
    data: str


_EXT_MAP = {
    "image/jpeg": "jpg",
    "image/jpg":  "jpg",
    "image/png":  "png",
    "image/webp": "webp",
    "image/gif":  "gif",
}

MAX_BYTES = 8 * 1024 * 1024


@router.post("/images/{product_id}", dependencies=[Depends(verify_admin)])
def upload_image(product_id: str, body: ImageUpload):
    product = get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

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

    images = list(product.get("images") or [])
    images.append(f"/{s3_key}")
    updated = update_product(product_id, {**product, "images": images})
    return {"images": updated.get("images", images)}


@router.delete("/images/{product_id}/{index}", dependencies=[Depends(verify_admin)])
def remove_image(
    product_id: str,
    index: int = Path(..., ge=0),
):
    product = get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    images = list(product.get("images") or [])
    if index >= len(images):
        raise HTTPException(status_code=404, detail="Image index out of range")

    removed_path = images.pop(index)

    s3_key = removed_path.lstrip("/")
    try:
        s3 = boto3.client("s3", region_name=settings.aws_region)
        s3.delete_object(Bucket=settings.images_bucket, Key=s3_key)
    except Exception:
        pass

    color_images = dict(product.get("color_images") or {})
    new_color_images = {}
    for color, idx in color_images.items():
        if idx == index:
            pass
        elif idx > index:
            new_color_images[color] = idx - 1
        else:
            new_color_images[color] = idx

    updated = update_product(
        product_id,
        {**product, "images": images, "color_images": new_color_images},
    )
    return {"images": updated.get("images", images)}
