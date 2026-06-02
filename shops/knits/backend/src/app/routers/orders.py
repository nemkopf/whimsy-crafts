import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.db.dynamodb import create_order, get_order
from app.models.order import OrderCreate

router = APIRouter()


@router.get("/{order_id}")
def get_single_order(order_id: str):
    order = get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.post("/")
def place_order(order: OrderCreate):
    total = sum(item.price * item.quantity for item in order.items)

    new_order = {
        "order_id": str(uuid.uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "pending",
        "total": total,
        **order.model_dump(),
    }

    return create_order(new_order)
