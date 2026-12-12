from sqlalchemy import Column, String, Boolean, Integer, ForeignKey
from sqlalchemy.orm import relationship

from .base import BaseModel


class Partner(BaseModel):
    __tablename__ = "partners"
    name = Column(String, nullable=False)
    url = Column(String, nullable=False)
    logo_url = Column(String, nullable=False)
    mcp_url = Column(String, nullable=False)
    locale = Column(String, nullable=False)
    affiliate_id = Column(String, nullable=False)
    official = Column(Boolean, default=False)
    categories = relationship("PartnerCategory", back_populates="partner")
    slug = Column(String, nullable=False)


class PartnerCategory(BaseModel):
    __tablename__ = "partner_categories"
    partner_id = Column(Integer, ForeignKey("partners.id"), nullable=False)
    partner = relationship("Partner", back_populates="categories")
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    category = relationship("Category", back_populates="categories_partner")
