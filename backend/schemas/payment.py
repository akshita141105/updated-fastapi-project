# schemas/payment.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class PaymentCreate(BaseModel):
    order_id: int
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class PaymentOut(BaseModel):
    id: int
    razorpay_order_id: str
    razorpay_payment_id: Optional[str]
    amount: float
    status: str
    created_at: datetime
    updated_at: datetime
    failure_reason: Optional[str]
    class Config:
        orm_mode = True