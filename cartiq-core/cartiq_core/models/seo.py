from sqlalchemy import Column, String

from .base import BaseModel


class SEOdetails(BaseModel):
    __tablename__ = "seo_details"
    namespaced_id = Column(String, nullable=False)
    seo_details = Column(String, nullable=False)
