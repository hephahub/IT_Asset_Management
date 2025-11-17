from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
import uuid

from ..database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, unique=True, nullable=False, index=True)
    description = Column(String, nullable=True)

    # Relationships
    assets = relationship("Asset", back_populates="category")
