from sqlalchemy import Column, DateTime, String, Boolean, Integer
from sqlalchemy.sql import func

import random
import string

from cartiq_core.database import Base


def generated_id():
    chars = string.ascii_letters + string.digits + '-_'
    return ''.join(random.choice(chars) for _ in range(11))


class BaseModel(Base):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    virtual_id = Column(String(11), default=generated_id, unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), index=True)

    def __repr__(self):
        return f"<{self.__class__.__name__} {self.id}>"
