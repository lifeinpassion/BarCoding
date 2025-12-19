"""
Seed script to populate the database with sample data.
Run this script after setting up the database to create initial data.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy.orm import Session
from app.db.base import SessionLocal, engine, Base
from app.models.user import User, UserRole
from app.models.warehouse import Warehouse, Zone, Rack, Shelf
from app.models.item import Item
from app.models.inventory import Inventory
from app.core.security import get_password_hash
from app.utils.barcode import generate_item_barcode
from datetime import date, timedelta


def create_tables():
    """Create all database tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created successfully")


def seed_users(db: Session):
    """Create sample users with different roles."""
    print("\nCreating users...")

    users_data = [
        {
            "username": "admin",
            "email": "admin@fng.com",
            "password": "admin123",
            "full_name": "System Administrator",
            "role": UserRole.ADMIN
        },
        {
            "username": "supervisor",
            "email": "supervisor@fng.com",
            "password": "super123",
            "full_name": "Warehouse Supervisor",
            "role": UserRole.SUPERVISOR
        },
        {
            "username": "staff1",
            "email": "staff1@fng.com",
            "password": "staff123",
            "full_name": "Warehouse Staff 1",
            "role": UserRole.WAREHOUSE_STAFF
        },
        {
            "username": "staff2",
            "email": "staff2@fng.com",
            "password": "staff123",
            "full_name": "Warehouse Staff 2",
            "role": UserRole.WAREHOUSE_STAFF
        }
    ]

    for user_data in users_data:
        # Check if user already exists
        existing_user = db.query(User).filter(User.username == user_data["username"]).first()
        if existing_user:
            print(f"  User '{user_data['username']}' already exists, skipping...")
            continue

        user = User(
            username=user_data["username"],
            email=user_data["email"],
            password_hash=get_password_hash(user_data["password"]),
            full_name=user_data["full_name"],
            role=user_data["role"],
            is_active=True
        )
        db.add(user)
        print(f"  ✓ Created user: {user_data['username']} ({user_data['role'].value})")

    db.commit()
    print("✓ Users created successfully")


def seed_warehouses(db: Session):
    """Create sample warehouse hierarchy."""
    print("\nCreating warehouse structure...")

    # Create warehouse
    warehouse = db.query(Warehouse).filter(Warehouse.code == "WH01").first()
    if not warehouse:
        warehouse = Warehouse(
            code="WH01",
            name="Main Warehouse",
            address="123 Industrial Park, City, State"
        )
        db.add(warehouse)
        db.commit()
        db.refresh(warehouse)
        print("  ✓ Created warehouse: Main Warehouse")
    else:
        print("  Warehouse 'WH01' already exists, skipping...")

    # Create zones
    zones_data = [
        {"code": "Z-A", "name": "Zone A - Electronics"},
        {"code": "Z-B", "name": "Zone B - Furniture"},
        {"code": "Z-C", "name": "Zone C - Consumables"}
    ]

    zones = []
    for zone_data in zones_data:
        zone = db.query(Zone).filter(
            Zone.warehouse_id == warehouse.id,
            Zone.code == zone_data["code"]
        ).first()

        if not zone:
            zone = Zone(
                warehouse_id=warehouse.id,
                code=zone_data["code"],
                name=zone_data["name"]
            )
            db.add(zone)
            db.commit()
            db.refresh(zone)
            print(f"  ✓ Created zone: {zone_data['name']}")
        zones.append(zone)

    # Create racks and shelves for each zone
    for zone in zones:
        for rack_num in range(1, 4):  # 3 racks per zone
            rack_code = f"R-{rack_num:02d}"
            rack = db.query(Rack).filter(
                Rack.zone_id == zone.id,
                Rack.code == rack_code
            ).first()

            if not rack:
                rack = Rack(
                    zone_id=zone.id,
                    code=rack_code,
                    name=f"Rack {rack_num}"
                )
                db.add(rack)
                db.commit()
                db.refresh(rack)

            # Create shelves for each rack
            for shelf_num in range(1, 5):  # 4 shelves per rack
                shelf_code = f"S-{shelf_num:02d}"
                shelf = db.query(Shelf).filter(
                    Shelf.rack_id == rack.id,
                    Shelf.code == shelf_code
                ).first()

                if not shelf:
                    shelf = Shelf(
                        rack_id=rack.id,
                        code=shelf_code,
                        name=f"Shelf {shelf_num}"
                    )
                    db.add(shelf)

    db.commit()
    print("✓ Warehouse structure created successfully")


def seed_items(db: Session):
    """Create sample items."""
    print("\nCreating items...")

    items_data = [
        # Electronics
        {"sku": "ELEC-001", "name": "Laptop Computer", "category": "Electronics", "unit": "pcs", "reorder_level": 10},
        {"sku": "ELEC-002", "name": "Wireless Mouse", "category": "Electronics", "unit": "pcs", "reorder_level": 50},
        {"sku": "ELEC-003", "name": "USB Cable", "category": "Electronics", "unit": "pcs", "reorder_level": 100},
        {"sku": "ELEC-004", "name": "Monitor 24 inch", "category": "Electronics", "unit": "pcs", "reorder_level": 15},
        {"sku": "ELEC-005", "name": "Keyboard Mechanical", "category": "Electronics", "unit": "pcs", "reorder_level": 30},

        # Furniture
        {"sku": "FURN-001", "name": "Office Chair", "category": "Furniture", "unit": "pcs", "reorder_level": 20},
        {"sku": "FURN-002", "name": "Office Desk", "category": "Furniture", "unit": "pcs", "reorder_level": 10},
        {"sku": "FURN-003", "name": "Filing Cabinet", "category": "Furniture", "unit": "pcs", "reorder_level": 5},
        {"sku": "FURN-004", "name": "Meeting Table", "category": "Furniture", "unit": "pcs", "reorder_level": 3},

        # Consumables
        {"sku": "CONS-001", "name": "Printer Paper A4", "category": "Consumables", "unit": "box", "reorder_level": 100},
        {"sku": "CONS-002", "name": "Staples Box", "category": "Consumables", "unit": "box", "reorder_level": 200},
        {"sku": "CONS-003", "name": "Pen Blue", "category": "Consumables", "unit": "pcs", "reorder_level": 500},
        {"sku": "CONS-004", "name": "Notebook A5", "category": "Consumables", "unit": "pcs", "reorder_level": 150},
        {"sku": "CONS-005", "name": "Sticky Notes", "category": "Consumables", "unit": "pack", "reorder_level": 100}
    ]

    for item_data in items_data:
        # Check if item already exists
        existing_item = db.query(Item).filter(Item.sku == item_data["sku"]).first()
        if existing_item:
            continue

        item = Item(
            sku=item_data["sku"],
            barcode=generate_item_barcode(item_data["sku"]),
            name=item_data["name"],
            description=f"Sample item: {item_data['name']}",
            category=item_data["category"],
            unit=item_data["unit"],
            reorder_level=item_data["reorder_level"]
        )
        db.add(item)
        print(f"  ✓ Created item: {item_data['name']} ({item_data['sku']})")

    db.commit()
    print("✓ Items created successfully")


def seed_inventory(db: Session):
    """Create sample inventory records."""
    print("\nCreating inventory records...")

    # Get all items
    items = db.query(Item).all()

    # Get some shelves
    shelves = db.query(Shelf).limit(20).all()

    if not shelves:
        print("  No shelves available, skipping inventory creation")
        return

    import random

    for i, item in enumerate(items):
        # Create 1-3 inventory records per item at different locations
        num_locations = random.randint(1, min(3, len(shelves)))

        for j in range(num_locations):
            shelf = shelves[(i * 3 + j) % len(shelves)]

            # Check if inventory already exists
            existing_inv = db.query(Inventory).filter(
                Inventory.item_id == item.id,
                Inventory.shelf_id == shelf.id
            ).first()

            if existing_inv:
                continue

            # Random quantity
            quantity = random.randint(10, 200)

            # Some items have expiry dates
            expiry_date = None
            if item.category == "Consumables" and random.random() > 0.5:
                expiry_date = date.today() + timedelta(days=random.randint(30, 365))

            inventory = Inventory(
                item_id=item.id,
                shelf_id=shelf.id,
                batch_lot=f"BATCH-{random.randint(1000, 9999)}",
                quantity=quantity,
                unit_price=random.uniform(10.0, 500.0),
                expiry_date=expiry_date
            )
            db.add(inventory)

    db.commit()
    print("✓ Inventory records created successfully")


def main():
    """Main seed function."""
    print("=" * 60)
    print("F&G Warehouse Barcode System - Database Seed Script")
    print("=" * 60)

    # Create tables
    create_tables()

    # Create database session
    db = SessionLocal()

    try:
        # Seed data
        seed_users(db)
        seed_warehouses(db)
        seed_items(db)
        seed_inventory(db)

        print("\n" + "=" * 60)
        print("✓ Database seeding completed successfully!")
        print("=" * 60)
        print("\nDefault user credentials:")
        print("  Admin:      username='admin',      password='admin123'")
        print("  Supervisor: username='supervisor', password='super123'")
        print("  Staff:      username='staff1',     password='staff123'")
        print("=" * 60)

    except Exception as e:
        print(f"\n✗ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
