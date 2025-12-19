"""
Warehouse location management API endpoints.
Handles Warehouse, Zone, Rack, and Shelf CRUD operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List

from app.db.base import get_db
from app.core.deps import get_current_active_user, require_role
from app.models.user import User, UserRole
from app.models.warehouse import Warehouse, Zone, Rack, Shelf
from app.schemas.warehouse import (
    Warehouse as WarehouseSchema, WarehouseCreate, WarehouseUpdate,
    Zone as ZoneSchema, ZoneCreate, ZoneUpdate,
    Rack as RackSchema, RackCreate, RackUpdate,
    Shelf as ShelfSchema, ShelfCreate, ShelfUpdate
)


router = APIRouter(prefix="/warehouses", tags=["Warehouses"])


# ===== Warehouse Endpoints =====

@router.get("/", response_model=List[WarehouseSchema])
async def list_warehouses(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all warehouses."""
    query = db.query(Warehouse)
    if active_only:
        query = query.filter(Warehouse.is_active == True)
    return query.offset(skip).limit(limit).all()


@router.post("/", response_model=WarehouseSchema, status_code=status.HTTP_201_CREATED)
async def create_warehouse(
    warehouse_data: WarehouseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """Create a new warehouse."""
    # Check if code already exists
    if db.query(Warehouse).filter(Warehouse.code == warehouse_data.code).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Warehouse code already exists"
        )

    new_warehouse = Warehouse(**warehouse_data.dict())
    db.add(new_warehouse)
    db.commit()
    db.refresh(new_warehouse)
    return new_warehouse


@router.get("/{warehouse_id}", response_model=WarehouseSchema)
async def get_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get warehouse by ID."""
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
    return warehouse


@router.put("/{warehouse_id}", response_model=WarehouseSchema)
async def update_warehouse(
    warehouse_id: int,
    warehouse_data: WarehouseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """Update a warehouse."""
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

    update_data = warehouse_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(warehouse, field, value)

    db.commit()
    db.refresh(warehouse)
    return warehouse


# ===== Zone Endpoints =====

@router.get("/{warehouse_id}/zones", response_model=List[ZoneSchema])
async def list_zones(
    warehouse_id: int,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all zones in a warehouse."""
    query = db.query(Zone).filter(Zone.warehouse_id == warehouse_id)
    if active_only:
        query = query.filter(Zone.is_active == True)
    return query.all()


@router.post("/zones", response_model=ZoneSchema, status_code=status.HTTP_201_CREATED)
async def create_zone(
    zone_data: ZoneCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.SUPERVISOR))
):
    """Create a new zone."""
    # Check if warehouse exists
    warehouse = db.query(Warehouse).filter(Warehouse.id == zone_data.warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

    # Check if code already exists in this warehouse
    if db.query(Zone).filter(
        Zone.warehouse_id == zone_data.warehouse_id,
        Zone.code == zone_data.code
    ).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Zone code already exists in this warehouse"
        )

    new_zone = Zone(**zone_data.dict())
    db.add(new_zone)
    db.commit()
    db.refresh(new_zone)
    return new_zone


@router.get("/zones/{zone_id}", response_model=ZoneSchema)
async def get_zone(
    zone_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get zone by ID."""
    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")
    return zone


@router.put("/zones/{zone_id}", response_model=ZoneSchema)
async def update_zone(
    zone_id: int,
    zone_data: ZoneUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.SUPERVISOR))
):
    """Update a zone."""
    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")

    update_data = zone_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(zone, field, value)

    db.commit()
    db.refresh(zone)
    return zone


# ===== Rack Endpoints =====

@router.get("/zones/{zone_id}/racks", response_model=List[RackSchema])
async def list_racks(
    zone_id: int,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all racks in a zone."""
    query = db.query(Rack).filter(Rack.zone_id == zone_id)
    if active_only:
        query = query.filter(Rack.is_active == True)
    return query.all()


@router.post("/racks", response_model=RackSchema, status_code=status.HTTP_201_CREATED)
async def create_rack(
    rack_data: RackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.SUPERVISOR))
):
    """Create a new rack."""
    # Check if zone exists
    zone = db.query(Zone).filter(Zone.id == rack_data.zone_id).first()
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")

    # Check if code already exists in this zone
    if db.query(Rack).filter(
        Rack.zone_id == rack_data.zone_id,
        Rack.code == rack_data.code
    ).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rack code already exists in this zone"
        )

    new_rack = Rack(**rack_data.dict())
    db.add(new_rack)
    db.commit()
    db.refresh(new_rack)
    return new_rack


@router.get("/racks/{rack_id}", response_model=RackSchema)
async def get_rack(
    rack_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get rack by ID."""
    rack = db.query(Rack).filter(Rack.id == rack_id).first()
    if not rack:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rack not found")
    return rack


@router.put("/racks/{rack_id}", response_model=RackSchema)
async def update_rack(
    rack_id: int,
    rack_data: RackUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.SUPERVISOR))
):
    """Update a rack."""
    rack = db.query(Rack).filter(Rack.id == rack_id).first()
    if not rack:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rack not found")

    update_data = rack_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rack, field, value)

    db.commit()
    db.refresh(rack)
    return rack


# ===== Shelf Endpoints =====

@router.get("/racks/{rack_id}/shelves", response_model=List[ShelfSchema])
async def list_shelves(
    rack_id: int,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all shelves in a rack."""
    query = db.query(Shelf).filter(Shelf.rack_id == rack_id)
    if active_only:
        query = query.filter(Shelf.is_active == True)
    return query.all()


@router.post("/shelves", response_model=ShelfSchema, status_code=status.HTTP_201_CREATED)
async def create_shelf(
    shelf_data: ShelfCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.SUPERVISOR))
):
    """Create a new shelf."""
    # Check if rack exists
    rack = db.query(Rack).filter(Rack.id == shelf_data.rack_id).first()
    if not rack:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rack not found")

    # Check if code already exists in this rack
    if db.query(Shelf).filter(
        Shelf.rack_id == shelf_data.rack_id,
        Shelf.code == shelf_data.code
    ).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Shelf code already exists in this rack"
        )

    new_shelf = Shelf(**shelf_data.dict())
    db.add(new_shelf)
    db.commit()
    db.refresh(new_shelf)
    return new_shelf


@router.get("/shelves/{shelf_id}", response_model=ShelfSchema)
async def get_shelf(
    shelf_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get shelf by ID."""
    shelf = db.query(Shelf).filter(Shelf.id == shelf_id).first()
    if not shelf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shelf not found")
    return shelf


@router.put("/shelves/{shelf_id}", response_model=ShelfSchema)
async def update_shelf(
    shelf_id: int,
    shelf_data: ShelfUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.SUPERVISOR))
):
    """Update a shelf."""
    shelf = db.query(Shelf).filter(Shelf.id == shelf_id).first()
    if not shelf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shelf not found")

    update_data = shelf_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(shelf, field, value)

    db.commit()
    db.refresh(shelf)
    return shelf
