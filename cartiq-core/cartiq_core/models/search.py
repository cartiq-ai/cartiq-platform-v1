from sqlalchemy import Column, String, Boolean, Integer, ForeignKey
from sqlalchemy.orm import relationship

from .base import BaseModel


class Search(BaseModel):
    __tablename__ = "searches"
    query = Column(String, nullable=False)
    locale = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user = relationship("User", back_populates="searches")
    clicks = relationship("UserClick", back_populates="search")
    saved_items = relationship("UserSavedItem", back_populates="search")
    featured_searches = relationship("FeaturedSearch", back_populates="search")
    products = relationship("Product", back_populates="search")
    recommendations = relationship("Recommendation", back_populates="search")
    slug = Column(String, nullable=False)
    anonymous_searches = relationship("AnonymousUserSearch", back_populates="search")


class AnonymousUserSearch(BaseModel):
    __tablename__ = "anonymous_user_searches"
    search_id = Column(Integer, ForeignKey("searches.id"), nullable=False)
    search = relationship("Search", back_populates="anonymous_searches")
    anonymous_user_id = Column(Integer, ForeignKey("anonymous_users.id"), nullable=False)
    anonymous_user = relationship("AnonymousUser", back_populates="searches")


class FeaturedSearch(BaseModel):
    __tablename__ = "featured_searches"
    search_id = Column(Integer, ForeignKey("searches.id"), nullable=False)
    search = relationship("Search", back_populates="featured_searches")
    featured = Column(Boolean, default=True)
