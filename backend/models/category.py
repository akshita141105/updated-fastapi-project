from sqlalchemy import Column, Integer, String, Text, ForeignKey, DECIMAL, TIMESTAMP, Boolean
from sqlalchemy.orm import relationship
import datetime
from database import Base



class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    slug = Column(String, unique=True)
    image_url = Column(String)

    subcategories = relationship("SubCategory", back_populates="category")