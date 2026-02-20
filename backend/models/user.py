from sqlalchemy import Column, Integer, String, Text, ForeignKey, DECIMAL, TIMESTAMP, Boolean,DateTime
from sqlalchemy.orm import relationship
import datetime
from database import Base
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.datetime.now(datetime.timezone.utc))
    is_admin = Column(Boolean,default=False)
    is_verified = Column(Boolean,default=False)
    verification_token = Column(String(255),nullable=True)
    token_expiry = Column(DateTime,nullable=True)
    profile_image = Column(String,nullable=True)

    orders = relationship("Order",back_populates="user")
    cart_items = relationship("CartItem", back_populates="user")
    addresses = relationship("Address", back_populates="user", cascade="all,delete-orphan")