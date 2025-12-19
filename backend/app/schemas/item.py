"""
Pydantic schemas for Item model.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class ItemBase(BaseModel):
    """Base item schema."""
    sku: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    category: Optional[str] = Field(None, max_length=100)
    unit: str = Field(..., min_length=1, max_length=20)
    reorder_level: int = Field(default=0, ge=0)


class ItemCreate(ItemBase):
    """Schema for creating a new item. Barcode is auto-generated."""
    barcode: Optional[str] = None  # Optional; will be auto-generated if not provided


class ItemUpdate(BaseModel):
    """Schema for updating an item."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    category: Optional[str] = Field(None, max_length=100)
    unit: Optional[str] = Field(None, min_length=1, max_length=20)
    reorder_level: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class Item(ItemBase):
    """Schema for item response."""
    id: int
    barcode: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
