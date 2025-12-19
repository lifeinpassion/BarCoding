"""
Warehouse operations API endpoints.
Handles inbound, outbound, and stock movement operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
from datetime import datetime

from app.db.base import get_db
from app.core.deps import get_current_active_user, require_role
from app.models.user import User, UserRole
from app.models.item import Item
from app.models.warehouse import Shelf
from app.models.inventory import Inventory
from app.models.transaction import StockTransaction, TransactionType
from app.schemas.inventory import (
    InboundTransaction, OutboundTransaction, MovementTransaction,
    StockTransaction as StockTransactionSchema,
    BarcodeScanRequest, BarcodeScanResponse
)


router = APIRouter(prefix="/operations", tags=["Operations"])


@router.post("/inbound", response_model=StockTransactionSchema, status_code=status.HTTP_201_CREATED)
async def receive_goods(
    transaction: InboundTransaction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Receive goods into the warehouse (inbound operation).
    Updates inventory and creates transaction record.
    """
    # Validate item exists
    item = db.query(Item).filter(Item.id == transaction.item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    # Validate shelf exists
    shelf = db.query(Shelf).filter(Shelf.id == transaction.to_shelf_id).first()
    if not shelf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shelf not found")

    # Find or create inventory record
    inventory = db.query(Inventory).filter(
        and_(
            Inventory.item_id == transaction.item_id,
            Inventory.shelf_id == transaction.to_shelf_id,
            Inventory.batch_lot == transaction.batch_lot
        )
    ).first()

    if inventory:
        # Update existing inventory
        inventory.quantity += transaction.quantity
        if transaction.unit_price:
            inventory.unit_price = transaction.unit_price
        if transaction.expiry_date:
            inventory.expiry_date = transaction.expiry_date
    else:
        # Create new inventory record
        inventory = Inventory(
            item_id=transaction.item_id,
            shelf_id=transaction.to_shelf_id,
            batch_lot=transaction.batch_lot,
            expiry_date=transaction.expiry_date,
            quantity=transaction.quantity,
            unit_price=transaction.unit_price
        )
        db.add(inventory)

    # Create transaction record
    stock_transaction = StockTransaction(
        transaction_type=TransactionType.INBOUND,
        item_id=transaction.item_id,
        to_shelf_id=transaction.to_shelf_id,
        batch_lot=transaction.batch_lot,
        quantity=transaction.quantity,
        unit_price=transaction.unit_price,
        expiry_date=transaction.expiry_date,
        reference_number=transaction.reference_number,
        notes=transaction.notes,
        performed_by=current_user.id,
        performed_at=datetime.utcnow()
    )
    db.add(stock_transaction)

    db.commit()
    db.refresh(stock_transaction)

    return stock_transaction


@router.post("/outbound", response_model=StockTransactionSchema, status_code=status.HTTP_201_CREATED)
async def issue_goods(
    transaction: OutboundTransaction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Issue goods from the warehouse (outbound operation).
    Updates inventory and creates transaction record.
    """
    # Validate item exists
    item = db.query(Item).filter(Item.id == transaction.item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    # Validate shelf exists
    shelf = db.query(Shelf).filter(Shelf.id == transaction.from_shelf_id).first()
    if not shelf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shelf not found")

    # Find inventory record
    inventory = db.query(Inventory).filter(
        and_(
            Inventory.item_id == transaction.item_id,
            Inventory.shelf_id == transaction.from_shelf_id,
            Inventory.batch_lot == transaction.batch_lot
        )
    ).first()

    if not inventory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No inventory found at this location with the specified batch"
        )

    # Check if enough quantity available
    if inventory.quantity < transaction.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient quantity. Available: {inventory.quantity}, Requested: {transaction.quantity}"
        )

    # Update inventory
    inventory.quantity -= transaction.quantity

    # Delete inventory record if quantity reaches zero
    if inventory.quantity == 0:
        db.delete(inventory)

    # Create transaction record
    stock_transaction = StockTransaction(
        transaction_type=TransactionType.OUTBOUND,
        item_id=transaction.item_id,
        from_shelf_id=transaction.from_shelf_id,
        batch_lot=transaction.batch_lot,
        quantity=transaction.quantity,
        reference_number=transaction.reference_number,
        notes=transaction.notes,
        performed_by=current_user.id,
        performed_at=datetime.utcnow()
    )
    db.add(stock_transaction)

    db.commit()
    db.refresh(stock_transaction)

    return stock_transaction


@router.post("/movement", response_model=StockTransactionSchema, status_code=status.HTTP_201_CREATED)
async def move_stock(
    transaction: MovementTransaction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Move stock between locations.
    Updates inventory at both locations and creates transaction record.
    """
    # Validate item exists
    item = db.query(Item).filter(Item.id == transaction.item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    # Validate shelves exist
    from_shelf = db.query(Shelf).filter(Shelf.id == transaction.from_shelf_id).first()
    to_shelf = db.query(Shelf).filter(Shelf.id == transaction.to_shelf_id).first()

    if not from_shelf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source shelf not found")
    if not to_shelf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Destination shelf not found")

    if transaction.from_shelf_id == transaction.to_shelf_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and destination shelves cannot be the same"
        )

    # Find source inventory
    from_inventory = db.query(Inventory).filter(
        and_(
            Inventory.item_id == transaction.item_id,
            Inventory.shelf_id == transaction.from_shelf_id,
            Inventory.batch_lot == transaction.batch_lot
        )
    ).first()

    if not from_inventory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No inventory found at source location with the specified batch"
        )

    # Check if enough quantity available
    if from_inventory.quantity < transaction.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient quantity. Available: {from_inventory.quantity}, Requested: {transaction.quantity}"
        )

    # Update source inventory
    from_inventory.quantity -= transaction.quantity
    expiry_date = from_inventory.expiry_date
    unit_price = from_inventory.unit_price

    # Delete source inventory if quantity reaches zero
    if from_inventory.quantity == 0:
        db.delete(from_inventory)

    # Find or create destination inventory
    to_inventory = db.query(Inventory).filter(
        and_(
            Inventory.item_id == transaction.item_id,
            Inventory.shelf_id == transaction.to_shelf_id,
            Inventory.batch_lot == transaction.batch_lot
        )
    ).first()

    if to_inventory:
        to_inventory.quantity += transaction.quantity
    else:
        to_inventory = Inventory(
            item_id=transaction.item_id,
            shelf_id=transaction.to_shelf_id,
            batch_lot=transaction.batch_lot,
            expiry_date=expiry_date,
            quantity=transaction.quantity,
            unit_price=unit_price
        )
        db.add(to_inventory)

    # Create transaction record
    stock_transaction = StockTransaction(
        transaction_type=TransactionType.MOVEMENT,
        item_id=transaction.item_id,
        from_shelf_id=transaction.from_shelf_id,
        to_shelf_id=transaction.to_shelf_id,
        batch_lot=transaction.batch_lot,
        quantity=transaction.quantity,
        expiry_date=expiry_date,
        unit_price=unit_price,
        notes=transaction.notes,
        performed_by=current_user.id,
        performed_at=datetime.utcnow()
    )
    db.add(stock_transaction)

    db.commit()
    db.refresh(stock_transaction)

    return stock_transaction


@router.post("/scan", response_model=BarcodeScanResponse)
async def scan_barcode(
    scan_request: BarcodeScanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Scan a barcode and retrieve item information with available inventory.
    """
    # Find item by barcode
    item = db.query(Item).filter(Item.barcode == scan_request.barcode).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No item found with this barcode"
        )

    # Get available inventory
    inventory_query = db.query(Inventory).filter(Inventory.item_id == item.id)

    if scan_request.shelf_id:
        inventory_query = inventory_query.filter(Inventory.shelf_id == scan_request.shelf_id)

    inventory_records = inventory_query.all()

    # Format inventory data
    available_inventory = [
        {
            "shelf_id": inv.shelf_id,
            "batch_lot": inv.batch_lot,
            "quantity": inv.quantity,
            "expiry_date": inv.expiry_date.isoformat() if inv.expiry_date else None,
            "unit_price": float(inv.unit_price) if inv.unit_price else None
        }
        for inv in inventory_records
    ]

    return BarcodeScanResponse(
        item_id=item.id,
        sku=item.sku,
        barcode=item.barcode,
        name=item.name,
        description=item.description,
        category=item.category,
        unit=item.unit,
        available_inventory=available_inventory
    )
