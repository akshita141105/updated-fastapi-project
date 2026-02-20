from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.order import Order, OrderStatus  # Make sure to import OrderStatus
from models.user import User
from schemas.order import OrderOut
from typing import List
from app.utils.auth_utils import get_current_user

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.get("/", response_model=List[OrderOut])
def get_my_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Return all orders that are paid (confirmed) or later status
    return db.query(Order).filter(
        Order.user_id == current_user.id,
        Order.status.in_([OrderStatus.confirmed.value,
                          "shipped",
                          "delivered"])
    ).all()

@router.get("/{order_id}", response_model=OrderOut)
def get_single_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id,
        Order.status.in_([OrderStatus.confirmed.value, "shipped", "delivered"])
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
