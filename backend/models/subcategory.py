from sqlalchemy import Column, Integer, String, Text, ForeignKey, DECIMAL, TIMESTAMP, Boolean
from sqlalchemy.orm import relationship
import datetime
from database import Base
from models.category import Category

from sqlalchemy.orm import relationship, column_property
from sqlalchemy import select
# ...

class SubCategory(Base):
    __tablename__ = "subcategories"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    slug = Column(String, unique=True)
    category_id = Column(Integer, ForeignKey("categories.id"))
    image_url = Column(String)

    category = relationship("Category", back_populates="subcategories")

    # 👇 Add this (category_slug shortcut)
    category_slug = column_property(
        select(Category.slug).where(Category.id == category_id).scalar_subquery()
    )