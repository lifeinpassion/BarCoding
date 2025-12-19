"""
Item master data model.
Stores information about products/items in the warehouse.
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Item(Base):
    """Item master data model."""

    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False, index=True)
    barcode = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(String(1000))
    category = Column(String(100), index=True)
    unit = Column(String(20), nullable=False)  # e.g., "pcs", "box", "kg"
    reorder_level = Column(Integer, default=0)  # Minimum stock level before reorder
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    inventory = relationship("Inventory", back_populates="item")
    transactions = relationship("StockTransaction", back_populates="item")

    def __repr__(self):
        return f"<Item(id={self.id}, sku='{self.sku}', name='{self.name}')>"
