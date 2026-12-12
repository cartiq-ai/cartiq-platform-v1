from sqlalchemy import Column, String, Integer, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship

from .base import BaseModel


class Product(BaseModel):
    __tablename__ = "products"
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    image_url = Column(String, nullable=False)
    url = Column(String, nullable=False)
    brand = Column(String, nullable=False)
    search_id = Column(Integer, ForeignKey("searches.id"), nullable=False)
    search = relationship("Search", back_populates="products")
    from_partner = Column(Boolean, default=False)
    clicks = relationship("UserClick", back_populates="product")
    saved_items = relationship("UserSavedItem", back_populates="product")
    categories = relationship("ProductCategory", back_populates="product")
    tags = Column(String, nullable=False)
    slug = Column(String, nullable=False)


class ProductCategory(BaseModel):
    __tablename__ = "product_categories"
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", back_populates="categories")
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    category = relationship("Category", back_populates="products")
