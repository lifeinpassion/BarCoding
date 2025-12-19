"""
Stock transaction model for audit trail.
Records all stock movements and operations.
"""
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Numeric, Enum, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base
import enum


class TransactionType(str, enum.Enum):
    """Stock transaction type enumeration."""
    INBOUND = "inbound"  # Receiving goods
    OUTBOUND = "outbound"  # Issuing goods
    MOVEMENT = "movement"  # Moving between locations
    ADJUSTMENT = "adjustment"  # Stock adjustments/corrections


class StockTransaction(Base):
    """
    Stock transaction model for complete audit trail.
    Records every stock movement with user attribution.
    """

    __tablename__ = "stock_transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_type = Column(Enum(TransactionType), nullable=False, index=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False, index=True)

    # Location fields (nullable based on transaction type)
    from_shelf_id = Column(Integer, ForeignKey("shelves.id"), index=True)  # Used for outbound/movement
    to_shelf_id = Column(Integer, ForeignKey("shelves.id"), index=True)  # Used for inbound/movement

    # Transaction details
    batch_lot = Column(String(50))
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2))
    expiry_date = Column(Date)
    reference_number = Column(String(100))  # PO number, DO number, etc.
    notes = Column(String(1000))

    # Audit fields
    performed_by = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    performed_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    item = relationship("Item", back_populates="transactions")
    from_shelf = relationship("Shelf", foreign_keys=[from_shelf_id])
    to_shelf = relationship("Shelf", foreign_keys=[to_shelf_id])
    user = relationship("User")

    def __repr__(self):
        return f"<StockTransaction(id={self.id}, type='{self.transaction_type}', item_id={self.item_id}, qty={self.quantity})>"
