from sqlalchemy import Column, Integer, String, DateTime, Text, func
from database import Base  # yaha Base tumhare SQLAlchemy setup ka declarative_base hai

class FAQ(Base):
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(100), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now())