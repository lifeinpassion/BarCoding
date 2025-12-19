"""
Pydantic schemas for Warehouse location hierarchy.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


# Warehouse schemas
class WarehouseBase(BaseModel):
    """Base warehouse schema."""
    code: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=100)
    address: Optional[str] = Field(None, max_length=500)


class WarehouseCreate(WarehouseBase):
    """Schema for creating a warehouse."""
    pass


class WarehouseUpdate(BaseModel):
    """Schema for updating a warehouse."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    address: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = None


class Warehouse(WarehouseBase):
    """Schema for warehouse response."""
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Zone schemas
class ZoneBase(BaseModel):
    """Base zone schema."""
    warehouse_id: int
    code: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=100)


class ZoneCreate(ZoneBase):
    """Schema for creating a zone."""
    pass


class ZoneUpdate(BaseModel):
    """Schema for updating a zone."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    is_active: Optional[bool] = None


class Zone(ZoneBase):
    """Schema for zone response."""
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Rack schemas
class RackBase(BaseModel):
    """Base rack schema."""
    zone_id: int
    code: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=100)


class RackCreate(RackBase):
    """Schema for creating a rack."""
    pass


class RackUpdate(BaseModel):
    """Schema for updating a rack."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    is_active: Optional[bool] = None


class Rack(RackBase):
    """Schema for rack response."""
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Shelf schemas
class ShelfBase(BaseModel):
    """Base shelf schema."""
    rack_id: int
    code: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=100)


class ShelfCreate(ShelfBase):
    """Schema for creating a shelf."""
    pass


class ShelfUpdate(BaseModel):
    """Schema for updating a shelf."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    is_active: Optional[bool] = None


class Shelf(ShelfBase):
    """Schema for shelf response."""
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Full location path schema
class LocationPath(BaseModel):
    """Complete location path from warehouse to shelf."""
    warehouse_code: str
    warehouse_name: str
    zone_code: str
    zone_name: str
    rack_code: str
    rack_name: str
    shelf_code: str
    shelf_name: str
    full_path: str  # e.g., "WH01/Z-A/R-01/S-03"
