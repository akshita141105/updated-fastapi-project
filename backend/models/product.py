from sqlalchemy import Column, Integer, String, Text, ForeignKey, DECIMAL,Date, TIMESTAMP, Boolean
from sqlalchemy.orm import relationship
import datetime
from sqlalchemy.dialects.postgresql import JSON
from database import Base

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(Text)
    price = Column(DECIMAL(10,2))
    subcategory_id = Column(Integer, ForeignKey("subcategories.id"))
    highlights = Column(JSON)
    # ...
    is_new = Column(Boolean,default=False)
    discount_percentage = Column(Integer,nullable=True)
    offer_expiry = Column(Date,nullable=True)
    cart_items = relationship("CartItem", back_populates="product") 
    colors = relationship("ProductColor", back_populates="product",lazy="joined")


class ProductColor(Base):
    __tablename__ = "product_colors"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    hex_code = Column(String)
    product_id = Column(Integer, ForeignKey("products.id"))

    product = relationship("Product", back_populates="colors")
    sizes = relationship("ProductSize", back_populates="color")
    images = relationship("ProductImage", back_populates="color",lazy="joined")

class ProductSize(Base):
    __tablename__ = "product_sizes"
    id = Column(Integer, primary_key=True)
    product_color_id = Column(Integer, ForeignKey("product_colors.id"))
    size = Column(String)
    stock = Column(Integer)

    color = relationship("ProductColor", back_populates="sizes")

class ProductImage(Base):
    __tablename__ = "product_images"
    id = Column(Integer, primary_key=True)
    product_color_id = Column(Integer, ForeignKey("product_colors.id"))
    image_url = Column(String)

    color = relationship("ProductColor", back_populates="images")