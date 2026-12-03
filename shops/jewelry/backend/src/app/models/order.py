from pydantic import BaseModel
from typing import Optional


class OrderItem(BaseModel):
    id: str
    name: str
    price: float
    quantity: int = 1
    size: str = ""
    color: str = ""
    emoji: str = ""


class Order(BaseModel):
    order_id: str
    stripe_session_id: str
    status: str
    items: list[OrderItem]
    subtotal: float
    total: float
    customer_email: str = ""
    shipping_name: str = ""
    shipping_address: dict = {}
    created_at: str = ""
