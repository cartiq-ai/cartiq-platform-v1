from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship

from .base import BaseModel


class Category(BaseModel):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    parent_id = Column(Integer, ForeignKey("categories.id"))
    parent = relationship("Category", back_populates="children", remote_side=[id])
    children = relationship("Category", back_populates="parent")
    products = relationship("ProductCategory", back_populates="category")
    categories_partner = relationship("PartnerCategory", back_populates="category")
    slug = Column(String, nullable=False)


class Tag(BaseModel):
    __tablename__ = "tags"
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    slug = Column(String, nullable=False)
