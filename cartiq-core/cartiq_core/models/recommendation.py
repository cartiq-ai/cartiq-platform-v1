from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship

from .base import BaseModel


class Recommendation(BaseModel):
    __tablename__ = "recommendations"
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="recommendations")
    search_id = Column(Integer, ForeignKey("searches.id"), nullable=False)
    search = relationship("Search", back_populates="recommendations")
    slug = Column(String, nullable=False)
