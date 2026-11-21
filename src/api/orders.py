from fastapi import APIRouter
from src.core.models import OrderCreate

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/")
def create_order(order: OrderCreate):
    return {"status": "created", "order": order}

@router.get("/{order_id}")
def get_order(order_id: int):
    return {"order_id": order_id, "status": "in_transit"}

@router.delete("/{order_id}")
def cancel_order(order_id: int):
    return {"order_id": order_id, "status": "cancelled"}
