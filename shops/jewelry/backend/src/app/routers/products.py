from botocore.exceptions import ClientError
from fastapi import APIRouter, HTTPException, Query, Depends

from app.auth import verify_admin
from app.db.dynamodb import (
    create_product, get_product, list_products, next_product_id,
    update_product, update_product_status,
)

router = APIRouter()

ID_PREFIX = "jew_"
STATUSES = {"for sale", "sold", "sold on ebay", "draft"}


class ProductUpdate:
    pass


from pydantic import BaseModel

class ProductUpdate(BaseModel):
    name: str
    category: str
    price: float
    description: str = ""
    sizes: list[str] = []
    colors: list[str] = []
    in_stock: bool = True
    emoji: str = ""
    images: list[str] = []
    details: dict[str, str] = {}
    color_images: dict[str, int] = {}


@router.get("/")
def get_products(category: str = Query(default=None)):
    return list_products(category=category)


@router.post("/", dependencies=[Depends(verify_admin)])
def create_new_product(body: ProductUpdate):
    """Create a product as a hidden draft; the admin publishes it by setting status to 'for sale'."""
    for _ in range(3):  # retry if two creates race for the same id
        product_id = next_product_id(ID_PREFIX)
        try:
            return create_product({**body.model_dump(), "id": product_id, "status": "draft"})
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
    raise HTTPException(status_code=409, detail="Could not allocate a product id, try again")


@router.get("/all", dependencies=[Depends(verify_admin)])
def get_all_products(category: str = Query(default=None)):
    return list_products(category=category, for_sale_only=False)


@router.get("/admin/{product_id}", dependencies=[Depends(verify_admin)])
def get_admin_product(product_id: str):
    product = get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/{product_id}")
def get_single_product(product_id: str):
    product = get_product(product_id)
    if product is None or product.get("status") != "for sale":
        raise HTTPException(status_code=404, detail="Product not found")
    return product


class StatusUpdate(BaseModel):
    status: str


@router.put("/{product_id}/status", dependencies=[Depends(verify_admin)])
def update_single_product_status(product_id: str, body: StatusUpdate):
    if get_product(product_id) is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if body.status not in STATUSES:
        raise HTTPException(status_code=400, detail=f"status must be one of: {STATUSES}")
    update_product_status(product_id, body.status)
    return {"id": product_id, "status": body.status}


@router.put("/{product_id}", dependencies=[Depends(verify_admin)])
def update_single_product(product_id: str, body: ProductUpdate):
    if get_product(product_id) is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return update_product(product_id, body.model_dump())
