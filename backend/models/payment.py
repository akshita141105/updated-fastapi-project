# models/payment.py
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime,Float
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
import enum

class PaymentStatus(enum.Enum):
    created = "created"
    captured = "captured"
    failed = "failed"

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)

    razorpay_order_id = Column(String, nullable=False)
    razorpay_payment_id = Column(String, nullable=True)
    razorpay_signature = Column(String, nullable=True)

    amount = Column(Float, nullable=False)
    currency = Column(String, default="INR")
    status = Column(String, default="created")   # created, captured, failed
    failure_reason = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    order = relationship("Order", back_populates="payments")