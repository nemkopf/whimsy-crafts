from pydantic import BaseModel


class ShippingAddress(BaseModel):
    name: str
    line1: str
    line2: str = ""
    city: str
    state: str
    zip_code: str
    country: str = "US"


class OrderItem(BaseModel):
    product_id: str
    name: str
    size: str
    color: str
    quantity: int
    price: float


class OrderCreate(BaseModel):
    items: list[OrderItem]
    customer_email: str
    shipping_address: ShippingAddress
    stripe_payment_intent_id: str


class Order(BaseModel):
    order_id: str
    created_at: str
    status: str
    items: list[OrderItem]
    total: float
    customer_email: str
    shipping_address: ShippingAddress
    stripe_payment_intent_id: str
