"""
Pydantic schemas for Inventory and Stock Transactions.
"""
from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
from app.models.transaction import TransactionType


# Inventory schemas
class InventoryBase(BaseModel):
    """Base inventory schema."""
    item_id: int
    shelf_id: int
    batch_lot: Optional[str] = Field(None, max_length=50)
    expiry_date: Optional[date] = None
    quantity: int = Field(..., ge=0)
    unit_price: Optional[Decimal] = Field(None, ge=0)


class InventoryCreate(InventoryBase):
    """Schema for creating inventory record."""
    pass


class InventoryUpdate(BaseModel):
    """Schema for updating inventory."""
    quantity: Optional[int] = Field(None, ge=0)
    unit_price: Optional[Decimal] = Field(None, ge=0)
    expiry_date: Optional[date] = None


class Inventory(InventoryBase):
    """Schema for inventory response."""
    id: int
    last_updated: datetime

    class Config:
        from_attributes = True


class InventoryDetail(Inventory):
    """Detailed inventory with item and location info."""
    item_name: str
    item_sku: str
    item_barcode: str
    location_path: str


# Stock transaction schemas
class StockTransactionBase(BaseModel):
    """Base stock transaction schema."""
    transaction_type: TransactionType
    item_id: int
    quantity: int = Field(..., gt=0)
    batch_lot: Optional[str] = Field(None, max_length=50)
    expiry_date: Optional[date] = None
    unit_price: Optional[Decimal] = Field(None, ge=0)
    reference_number: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = Field(None, max_length=1000)


class InboundTransaction(BaseModel):
    """Schema for inbound (receiving) transaction."""
    item_id: int
    to_shelf_id: int
    quantity: int = Field(..., gt=0)
    batch_lot: Optional[str] = Field(None, max_length=50)
    expiry_date: Optional[date] = None
    unit_price: Optional[Decimal] = Field(None, ge=0)
    reference_number: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class OutboundTransaction(BaseModel):
    """Schema for outbound (issue) transaction."""
    item_id: int
    from_shelf_id: int
    quantity: int = Field(..., gt=0)
    batch_lot: Optional[str] = Field(None, max_length=50)
    reference_number: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class MovementTransaction(BaseModel):
    """Schema for stock movement between locations."""
    item_id: int
    from_shelf_id: int
    to_shelf_id: int
    quantity: int = Field(..., gt=0)
    batch_lot: Optional[str] = Field(None, max_length=50)
    notes: Optional[str] = None


class StockTransactionCreate(StockTransactionBase):
    """Schema for creating a stock transaction."""
    from_shelf_id: Optional[int] = None
    to_shelf_id: Optional[int] = None


class StockTransaction(StockTransactionBase):
    """Schema for stock transaction response."""
    id: int
    from_shelf_id: Optional[int]
    to_shelf_id: Optional[int]
    performed_by: int
    performed_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


# Barcode scanning schemas
class BarcodeScanRequest(BaseModel):
    """Schema for barcode scan request."""
    barcode: str = Field(..., min_length=1)
    shelf_id: Optional[int] = None


class BarcodeScanResponse(BaseModel):
    """Schema for barcode scan response."""
    item_id: int
    sku: str
    barcode: str
    name: str
    description: Optional[str]
    category: Optional[str]
    unit: str
    available_inventory: list[dict]  # List of available inventory records
