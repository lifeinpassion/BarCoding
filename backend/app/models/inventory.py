"""
Inventory model for tracking stock levels at shelf locations.
"""
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Inventory(Base):
    """
    Inventory model tracking current stock levels.
    Tracks items by shelf location and batch/lot.
    """

    __tablename__ = "inventory"
    __table_args__ = (
        UniqueConstraint('item_id', 'shelf_id', 'batch_lot', name='uq_inventory_item_shelf_batch'),
    )

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id", ondelete="CASCADE"), nullable=False, index=True)
    shelf_id = Column(Integer, ForeignKey("shelves.id", ondelete="CASCADE"), nullable=False, index=True)
    batch_lot = Column(String(50), index=True)  # Batch or lot number
    expiry_date = Column(Date, index=True)  # For perishable items
    quantity = Column(Integer, nullable=False, default=0)
    unit_price = Column(Numeric(10, 2))  # Price per unit
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    item = relationship("Item", back_populates="inventory")
    shelf = relationship("Shelf", back_populates="inventory")

    def __repr__(self):
        return f"<Inventory(id={self.id}, item_id={self.item_id}, shelf_id={self.shelf_id}, qty={self.quantity})>"
