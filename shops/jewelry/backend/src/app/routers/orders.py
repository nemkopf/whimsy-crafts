from fastapi import APIRouter, HTTPException, Depends
from app.auth import verify_admin
from app.db.dynamodb import get_order, orders_table

router = APIRouter()


@router.get("/{order_id}", dependencies=[Depends(verify_admin)])
def get_single_order(order_id: str):
    order = get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.get("/", dependencies=[Depends(verify_admin)])
def list_orders():
    response = orders_table.scan()
    return response.get("Items", [])
