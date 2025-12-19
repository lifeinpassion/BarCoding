"""
Item master data API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List

from app.db.base import get_db
from app.core.deps import get_current_active_user, require_role
from app.models.user import User, UserRole
from app.models.item import Item
from app.schemas.item import Item as ItemSchema, ItemCreate, ItemUpdate
from app.utils.barcode import generate_barcode_code128, generate_item_barcode, create_printable_label


router = APIRouter(prefix="/items", tags=["Items"])


@router.get("/", response_model=List[ItemSchema])
async def list_items(
    skip: int = 0,
    limit: int = 100,
    category: str = None,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    List all items with optional filtering.
    """
    query = db.query(Item)

    if active_only:
        query = query.filter(Item.is_active == True)

    if category:
        query = query.filter(Item.category == category)

    items = query.offset(skip).limit(limit).all()
    return items


@router.get("/{item_id}", response_model=ItemSchema)
async def get_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get item by ID.
    """
    item = db.query(Item).filter(Item.id == item_id).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    return item


@router.get("/barcode/{barcode}", response_model=ItemSchema)
async def get_item_by_barcode(
    barcode: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get item by barcode (for scanning).
    """
    item = db.query(Item).filter(Item.barcode == barcode).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found with this barcode"
        )

    return item


@router.post("/", response_model=ItemSchema, status_code=status.HTTP_201_CREATED)
async def create_item(
    item_data: ItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.SUPERVISOR))
):
    """
    Create a new item.
    Barcode is auto-generated if not provided.
    """
    # Check if SKU already exists
    if db.query(Item).filter(Item.sku == item_data.sku).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SKU already exists"
        )

    # Generate barcode if not provided
    barcode = item_data.barcode if item_data.barcode else generate_item_barcode(item_data.sku)

    # Check if barcode already exists
    if db.query(Item).filter(Item.barcode == barcode).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Barcode already exists"
        )

    # Create new item
    new_item = Item(
        sku=item_data.sku,
        barcode=barcode,
        name=item_data.name,
        description=item_data.description,
        category=item_data.category,
        unit=item_data.unit,
        reorder_level=item_data.reorder_level,
        is_active=True
    )

    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return new_item


@router.put("/{item_id}", response_model=ItemSchema)
async def update_item(
    item_id: int,
    item_data: ItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.SUPERVISOR))
):
    """
    Update an item.
    """
    item = db.query(Item).filter(Item.id == item_id).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    # Update fields
    update_data = item_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)

    db.commit()
    db.refresh(item)

    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """
    Delete an item (soft delete by setting is_active=False).
    """
    item = db.query(Item).filter(Item.id == item_id).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    item.is_active = False
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{item_id}/barcode-image")
async def get_item_barcode_image(
    item_id: int,
    format: str = "code128",  # or "qr"
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get barcode image for an item.
    Returns base64 encoded image.
    """
    item = db.query(Item).filter(Item.id == item_id).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    if format == "qr":
        from app.utils.barcode import generate_qrcode
        barcode_img = generate_qrcode(item.barcode, return_format="base64")
    else:
        barcode_img = generate_barcode_code128(item.barcode, return_format="base64")

    return {"barcode": item.barcode, "image": barcode_img}


@router.get("/{item_id}/label")
async def get_item_label(
    item_id: int,
    include_qr: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get printable label for an item.
    """
    item = db.query(Item).filter(Item.id == item_id).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    label_bytes = create_printable_label(
        item_name=item.name,
        sku=item.sku,
        barcode_data=item.barcode,
        include_qr=include_qr
    )

    return Response(
        content=label_bytes,
        media_type="image/png",
        headers={"Content-Disposition": f"attachment; filename=label_{item.sku}.png"}
    )
