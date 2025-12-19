"""
Pydantic schemas package.
"""
from app.schemas.user import (
    User, UserCreate, UserUpdate, UserInDB,
    Token, TokenData
)
from app.schemas.item import Item, ItemCreate, ItemUpdate
from app.schemas.warehouse import (
    Warehouse, WarehouseCreate, WarehouseUpdate,
    Zone, ZoneCreate, ZoneUpdate,
    Rack, RackCreate, RackUpdate,
    Shelf, ShelfCreate, ShelfUpdate,
    LocationPath
)
from app.schemas.inventory import (
    Inventory, InventoryCreate, InventoryUpdate, InventoryDetail,
    StockTransaction, StockTransactionCreate,
    InboundTransaction, OutboundTransaction, MovementTransaction,
    BarcodeScanRequest, BarcodeScanResponse
)

__all__ = [
    # User schemas
    "User", "UserCreate", "UserUpdate", "UserInDB",
    "Token", "TokenData",
    # Item schemas
    "Item", "ItemCreate", "ItemUpdate",
    # Warehouse schemas
    "Warehouse", "WarehouseCreate", "WarehouseUpdate",
    "Zone", "ZoneCreate", "ZoneUpdate",
    "Rack", "RackCreate", "RackUpdate",
    "Shelf", "ShelfCreate", "ShelfUpdate",
    "LocationPath",
    # Inventory schemas
    "Inventory", "InventoryCreate", "InventoryUpdate", "InventoryDetail",
    "StockTransaction", "StockTransactionCreate",
    "InboundTransaction", "OutboundTransaction", "MovementTransaction",
    "BarcodeScanRequest", "BarcodeScanResponse",
]
