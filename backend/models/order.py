from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime,Enum
from sqlalchemy.orm import relationship
from .payment import Payment
from datetime import datetime
from database import Base
import enum

class OrderStatus(enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    shipped = "shipped"
    delivered = "delivered"
    failed = "failed"

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"),nullable=False)
    address_id = Column(Integer,ForeignKey("addresses.id"), nullable=False)
    full_address = Column(String, nullable=False)
    total_price = Column(Float, nullable=False)
    status = Column(String, default="pending")
    expected_delivery = Column(DateTime)
    tracking_number = Column(String)
    courier_name=Column(String)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now,onupdate=datetime.now)

    address = relationship("Address",back_populates="orders")
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="orders", cascade="all, delete")
    payments = relationship("Payment",back_populates="order",cascade="all,delete")

class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    color = Column(String)
    size = Column(String)
    image = Column(String)

    orders = relationship("Order", back_populates="items")


