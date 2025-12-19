"""
Inventory and reporting API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
from datetime import datetime, date, timedelta

from app.db.base import get_db
from app.core.deps import get_current_active_user
from app.models.user import User
from app.models.item import Item
from app.models.warehouse import Shelf, Rack, Zone, Warehouse
from app.models.inventory import Inventory
from app.models.transaction import StockTransaction, TransactionType
from app.schemas.inventory import Inventory as InventorySchema, StockTransaction as StockTransactionSchema


router = APIRouter(prefix="/inventory", tags=["Inventory & Reports"])


@router.get("/", response_model=List[dict])
async def get_inventory_summary(
    item_id: Optional[int] = None,
    shelf_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get inventory summary with filtering options.
    Returns detailed inventory with item and location information.
    """
    # Build query
    query = db.query(
        Inventory,
        Item.sku,
        Item.barcode,
        Item.name.label('item_name'),
        Item.category,
        Item.unit,
        Shelf.code.label('shelf_code'),
        Rack.code.label('rack_code'),
        Zone.code.label('zone_code'),
        Warehouse.code.label('warehouse_code')
    ).join(Item, Inventory.item_id == Item.id)\
     .join(Shelf, Inventory.shelf_id == Shelf.id)\
     .join(Rack, Shelf.rack_id == Rack.id)\
     .join(Zone, Rack.zone_id == Zone.id)\
     .join(Warehouse, Zone.warehouse_id == Warehouse.id)

    # Apply filters
    if item_id:
        query = query.filter(Inventory.item_id == item_id)
    if shelf_id:
        query = query.filter(Inventory.shelf_id == shelf_id)
    if warehouse_id:
        query = query.filter(Warehouse.id == warehouse_id)
    if category:
        query = query.filter(Item.category == category)

    results = query.offset(skip).limit(limit).all()

    # Format response
    inventory_data = []
    for result in results:
        inv = result[0]
        location_path = f"{result.warehouse_code}/{result.zone_code}/{result.rack_code}/{result.shelf_code}"

        inventory_data.append({
            "inventory_id": inv.id,
            "item_id": inv.item_id,
            "sku": result.sku,
            "barcode": result.barcode,
            "item_name": result.item_name,
            "category": result.category,
            "unit": result.unit,
            "shelf_id": inv.shelf_id,
            "location_path": location_path,
            "batch_lot": inv.batch_lot,
            "quantity": inv.quantity,
            "unit_price": float(inv.unit_price) if inv.unit_price else None,
            "expiry_date": inv.expiry_date.isoformat() if inv.expiry_date else None,
            "last_updated": inv.last_updated.isoformat()
        })

    return inventory_data


@router.get("/item/{item_id}", response_model=List[dict])
async def get_item_inventory(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all inventory records for a specific item across all locations.
    """
    # Check if item exists
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    # Get inventory
    query = db.query(
        Inventory,
        Shelf.code.label('shelf_code'),
        Shelf.name.label('shelf_name'),
        Rack.code.label('rack_code'),
        Zone.code.label('zone_code'),
        Warehouse.code.label('warehouse_code'),
        Warehouse.name.label('warehouse_name')
    ).join(Shelf, Inventory.shelf_id == Shelf.id)\
     .join(Rack, Shelf.rack_id == Rack.id)\
     .join(Zone, Rack.zone_id == Zone.id)\
     .join(Warehouse, Zone.warehouse_id == Warehouse.id)\
     .filter(Inventory.item_id == item_id)

    results = query.all()

    inventory_data = []
    total_quantity = 0

    for result in results:
        inv = result[0]
        location_path = f"{result.warehouse_code}/{result.zone_code}/{result.rack_code}/{result.shelf_code}"

        inventory_data.append({
            "shelf_id": inv.shelf_id,
            "location_path": location_path,
            "warehouse": result.warehouse_name,
            "batch_lot": inv.batch_lot,
            "quantity": inv.quantity,
            "unit_price": float(inv.unit_price) if inv.unit_price else None,
            "expiry_date": inv.expiry_date.isoformat() if inv.expiry_date else None,
            "last_updated": inv.last_updated.isoformat()
        })
        total_quantity += inv.quantity

    return {
        "item_id": item.id,
        "sku": item.sku,
        "name": item.name,
        "total_quantity": total_quantity,
        "unit": item.unit,
        "reorder_level": item.reorder_level,
        "locations": inventory_data
    }


@router.get("/low-stock", response_model=List[dict])
async def get_low_stock_items(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get items with stock levels below reorder level.
    """
    # Get total quantity per item
    subquery = db.query(
        Inventory.item_id,
        func.sum(Inventory.quantity).label('total_quantity')
    ).group_by(Inventory.item_id).subquery()

    # Join with items and filter
    results = db.query(
        Item,
        subquery.c.total_quantity
    ).outerjoin(subquery, Item.id == subquery.c.item_id)\
     .filter(
        or_(
            and_(Item.reorder_level > 0, subquery.c.total_quantity < Item.reorder_level),
            and_(Item.reorder_level > 0, subquery.c.total_quantity == None)
        )
    ).all()

    low_stock_items = []
    for item, total_qty in results:
        low_stock_items.append({
            "item_id": item.id,
            "sku": item.sku,
            "name": item.name,
            "category": item.category,
            "current_stock": total_qty if total_qty else 0,
            "reorder_level": item.reorder_level,
            "shortage": item.reorder_level - (total_qty if total_qty else 0)
        })

    return low_stock_items


@router.get("/expiring-soon", response_model=List[dict])
async def get_expiring_items(
    days_ahead: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get inventory items expiring within specified days.
    """
    cutoff_date = date.today() + timedelta(days=days_ahead)

    results = db.query(
        Inventory,
        Item.sku,
        Item.name.label('item_name'),
        Shelf.code.label('shelf_code'),
        Rack.code.label('rack_code'),
        Zone.code.label('zone_code'),
        Warehouse.code.label('warehouse_code')
    ).join(Item, Inventory.item_id == Item.id)\
     .join(Shelf, Inventory.shelf_id == Shelf.id)\
     .join(Rack, Shelf.rack_id == Rack.id)\
     .join(Zone, Rack.zone_id == Zone.id)\
     .join(Warehouse, Zone.warehouse_id == Warehouse.id)\
     .filter(
        Inventory.expiry_date != None,
        Inventory.expiry_date <= cutoff_date,
        Inventory.quantity > 0
    ).order_by(Inventory.expiry_date).all()

    expiring_items = []
    for result in results:
        inv = result[0]
        location_path = f"{result.warehouse_code}/{result.zone_code}/{result.rack_code}/{result.shelf_code}"
        days_until_expiry = (inv.expiry_date - date.today()).days

        expiring_items.append({
            "item_id": inv.item_id,
            "sku": result.sku,
            "item_name": result.item_name,
            "location_path": location_path,
            "batch_lot": inv.batch_lot,
            "quantity": inv.quantity,
            "expiry_date": inv.expiry_date.isoformat(),
            "days_until_expiry": days_until_expiry,
            "status": "expired" if days_until_expiry < 0 else "expiring_soon"
        })

    return expiring_items


@router.get("/transactions", response_model=List[dict])
async def get_transaction_history(
    item_id: Optional[int] = None,
    transaction_type: Optional[TransactionType] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get stock transaction history with filtering.
    """
    query = db.query(
        StockTransaction,
        Item.sku,
        Item.name.label('item_name'),
        User.username.label('performed_by_username')
    ).join(Item, StockTransaction.item_id == Item.id)\
     .join(User, StockTransaction.performed_by == User.id)

    # Apply filters
    if item_id:
        query = query.filter(StockTransaction.item_id == item_id)
    if transaction_type:
        query = query.filter(StockTransaction.transaction_type == transaction_type)
    if start_date:
        query = query.filter(StockTransaction.performed_at >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        query = query.filter(StockTransaction.performed_at <= datetime.combine(end_date, datetime.max.time()))

    results = query.order_by(StockTransaction.performed_at.desc()).offset(skip).limit(limit).all()

    transactions = []
    for result in results:
        trans = result[0]
        transactions.append({
            "transaction_id": trans.id,
            "transaction_type": trans.transaction_type.value,
            "item_id": trans.item_id,
            "sku": result.sku,
            "item_name": result.item_name,
            "from_shelf_id": trans.from_shelf_id,
            "to_shelf_id": trans.to_shelf_id,
            "batch_lot": trans.batch_lot,
            "quantity": trans.quantity,
            "unit_price": float(trans.unit_price) if trans.unit_price else None,
            "expiry_date": trans.expiry_date.isoformat() if trans.expiry_date else None,
            "reference_number": trans.reference_number,
            "notes": trans.notes,
            "performed_by": result.performed_by_username,
            "performed_at": trans.performed_at.isoformat()
        })

    return transactions


@router.get("/dashboard-stats")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get dashboard statistics and key metrics.
    """
    # Total items
    total_items = db.query(func.count(Item.id)).filter(Item.is_active == True).scalar()

    # Total inventory value
    total_value = db.query(
        func.sum(Inventory.quantity * Inventory.unit_price)
    ).filter(Inventory.unit_price != None).scalar() or 0

    # Low stock count
    subquery = db.query(
        Inventory.item_id,
        func.sum(Inventory.quantity).label('total_quantity')
    ).group_by(Inventory.item_id).subquery()

    low_stock_count = db.query(func.count()).select_from(Item)\
        .outerjoin(subquery, Item.id == subquery.c.item_id)\
        .filter(
            or_(
                and_(Item.reorder_level > 0, subquery.c.total_quantity < Item.reorder_level),
                and_(Item.reorder_level > 0, subquery.c.total_quantity == None)
            )
        ).scalar()

    # Expiring soon count (30 days)
    cutoff_date = date.today() + timedelta(days=30)
    expiring_count = db.query(func.count(Inventory.id))\
        .filter(
            Inventory.expiry_date != None,
            Inventory.expiry_date <= cutoff_date,
            Inventory.quantity > 0
        ).scalar()

    # Recent transactions (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_inbound = db.query(func.count(StockTransaction.id))\
        .filter(
            StockTransaction.transaction_type == TransactionType.INBOUND,
            StockTransaction.performed_at >= seven_days_ago
        ).scalar()

    recent_outbound = db.query(func.count(StockTransaction.id))\
        .filter(
            StockTransaction.transaction_type == TransactionType.OUTBOUND,
            StockTransaction.performed_at >= seven_days_ago
        ).scalar()

    return {
        "total_items": total_items,
        "total_inventory_value": float(total_value),
        "low_stock_items": low_stock_count,
        "expiring_soon_items": expiring_count,
        "recent_inbound_transactions": recent_inbound,
        "recent_outbound_transactions": recent_outbound
    }
