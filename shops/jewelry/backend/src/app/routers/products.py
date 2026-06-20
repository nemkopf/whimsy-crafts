from fastapi import APIRouter, HTTPException, Query, Depends

from app.auth import verify_admin
from app.db.dynamodb import get_product, list_products, update_product

router = APIRouter()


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


@router.get("/{product_id}")
def get_single_product(product_id: str):
    product = get_product(product_id)
    if product is None or product.get("status") != "for sale":
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.put("/{product_id}", dependencies=[Depends(verify_admin)])
def update_single_product(product_id: str, body: ProductUpdate):
    if get_product(product_id) is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return update_product(product_id, body.model_dump())
