# Warehouse Barcode System - Database Schema

## ER Diagram (Text Representation)

```
┌─────────────────┐
│     Users       │
├─────────────────┤
│ id (PK)         │
│ username        │
│ email           │
│ password_hash   │
│ full_name       │
│ role            │◄──────────┐
│ is_active       │           │
│ created_at      │           │
│ updated_at      │           │
└─────────────────┘           │
                              │
┌─────────────────┐           │
│   Warehouses    │           │
├─────────────────┤           │
│ id (PK)         │           │
│ code            │           │
│ name            │           │
│ address         │           │
│ is_active       │           │
│ created_at      │           │
└────────┬────────┘           │
         │                    │
         │ 1:N                │
         │                    │
┌────────▼────────┐           │
│     Zones       │           │
├─────────────────┤           │
│ id (PK)         │           │
│ warehouse_id FK │           │
│ code            │           │
│ name            │           │
│ is_active       │           │
└────────┬────────┘           │
         │                    │
         │ 1:N                │
         │                    │
┌────────▼────────┐           │
│     Racks       │           │
├─────────────────┤           │
│ id (PK)         │           │
│ zone_id (FK)    │           │
│ code            │           │
│ name            │           │
│ is_active       │           │
└────────┬────────┘           │
         │                    │
         │ 1:N                │
         │                    │
┌────────▼────────┐           │
│    Shelves      │           │
├─────────────────┤           │
│ id (PK)         │           │
│ rack_id (FK)    │           │
│ code            │           │
│ name            │           │
│ is_active       │           │
└────────┬────────┘           │
         │                    │
         │                    │
┌─────────────────┐           │
│     Items       │           │
├─────────────────┤           │
│ id (PK)         │           │
│ sku             │◄──────────┼──────────┐
│ barcode         │           │          │
│ name            │           │          │
│ description     │           │          │
│ category        │           │          │
│ unit            │           │          │
│ reorder_level   │           │          │
│ is_active       │           │          │
│ created_at      │           │          │
│ updated_at      │           │          │
└─────────────────┘           │          │
         │                    │          │
         │ 1:N                │          │
         │                    │          │
┌────────▼────────┐           │          │
│   Inventory     │           │          │
├─────────────────┤           │          │
│ id (PK)         │           │          │
│ item_id (FK)    │           │          │
│ shelf_id (FK)   │───────────┘          │
│ batch_lot       │                      │
│ expiry_date     │                      │
│ quantity        │                      │
│ unit_price      │                      │
│ last_updated    │                      │
└─────────────────┘                      │
         │                               │
         │                               │
         │ 1:N                           │
         │                               │
┌────────▼────────────────┐              │
│  StockTransactions      │              │
├─────────────────────────┤              │
│ id (PK)                 │              │
│ transaction_type        │              │
│ item_id (FK)            │──────────────┘
│ from_shelf_id (FK)      │
│ to_shelf_id (FK)        │
│ batch_lot               │
│ quantity                │
│ unit_price              │
│ expiry_date             │
│ reference_number        │
│ notes                   │
│ performed_by (FK)       │──────────────┐
│ performed_at            │              │
│ created_at              │              │
└─────────────────────────┘              │
                                         │
                                         └──────┘
```

## Table Definitions

### 1. users
Stores user accounts and authentication information.

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'supervisor', 'warehouse_staff')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
```

### 2. warehouses
Stores warehouse master data.

```sql
CREATE TABLE warehouses (
    id SERIAL PRIMARY KEY,
    code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    address TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_warehouses_code ON warehouses(code);
```

### 3. zones
Stores zone information within warehouses.

```sql
CREATE TABLE zones (
    id SERIAL PRIMARY KEY,
    warehouse_id INTEGER NOT NULL REFERENCES warehouses(id) ON DELETE CASCADE,
    code VARCHAR(20) NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(warehouse_id, code)
);

CREATE INDEX idx_zones_warehouse_id ON zones(warehouse_id);
CREATE INDEX idx_zones_code ON zones(code);
```

### 4. racks
Stores rack information within zones.

```sql
CREATE TABLE racks (
    id SERIAL PRIMARY KEY,
    zone_id INTEGER NOT NULL REFERENCES zones(id) ON DELETE CASCADE,
    code VARCHAR(20) NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(zone_id, code)
);

CREATE INDEX idx_racks_zone_id ON racks(zone_id);
CREATE INDEX idx_racks_code ON racks(code);
```

### 5. shelves
Stores shelf information within racks.

```sql
CREATE TABLE shelves (
    id SERIAL PRIMARY KEY,
    rack_id INTEGER NOT NULL REFERENCES racks(id) ON DELETE CASCADE,
    code VARCHAR(20) NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(rack_id, code)
);

CREATE INDEX idx_shelves_rack_id ON shelves(rack_id);
CREATE INDEX idx_shelves_code ON shelves(code);
```

### 6. items
Stores item master data.

```sql
CREATE TABLE items (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(50) UNIQUE NOT NULL,
    barcode VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    unit VARCHAR(20) NOT NULL,
    reorder_level INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_items_sku ON items(sku);
CREATE INDEX idx_items_barcode ON items(barcode);
CREATE INDEX idx_items_category ON items(category);
```

### 7. inventory
Stores current inventory levels at each shelf location.

```sql
CREATE TABLE inventory (
    id SERIAL PRIMARY KEY,
    item_id INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    shelf_id INTEGER NOT NULL REFERENCES shelves(id) ON DELETE CASCADE,
    batch_lot VARCHAR(50),
    expiry_date DATE,
    quantity INTEGER NOT NULL DEFAULT 0,
    unit_price DECIMAL(10, 2),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(item_id, shelf_id, batch_lot)
);

CREATE INDEX idx_inventory_item_id ON inventory(item_id);
CREATE INDEX idx_inventory_shelf_id ON inventory(shelf_id);
CREATE INDEX idx_inventory_batch_lot ON inventory(batch_lot);
CREATE INDEX idx_inventory_expiry_date ON inventory(expiry_date);
```

### 8. stock_transactions
Stores all stock movements and transactions (audit trail).

```sql
CREATE TABLE stock_transactions (
    id SERIAL PRIMARY KEY,
    transaction_type VARCHAR(20) NOT NULL CHECK (transaction_type IN ('inbound', 'outbound', 'movement', 'adjustment')),
    item_id INTEGER NOT NULL REFERENCES items(id),
    from_shelf_id INTEGER REFERENCES shelves(id),
    to_shelf_id INTEGER REFERENCES shelves(id),
    batch_lot VARCHAR(50),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2),
    expiry_date DATE,
    reference_number VARCHAR(100),
    notes TEXT,
    performed_by INTEGER NOT NULL REFERENCES users(id),
    performed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_stock_transactions_type ON stock_transactions(transaction_type);
CREATE INDEX idx_stock_transactions_item_id ON stock_transactions(item_id);
CREATE INDEX idx_stock_transactions_from_shelf ON stock_transactions(from_shelf_id);
CREATE INDEX idx_stock_transactions_to_shelf ON stock_transactions(to_shelf_id);
CREATE INDEX idx_stock_transactions_performed_at ON stock_transactions(performed_at);
CREATE INDEX idx_stock_transactions_performed_by ON stock_transactions(performed_by);
```

## Business Rules

1. **Barcode Uniqueness**: Each item must have a unique barcode
2. **Location Hierarchy**: Warehouse → Zone → Rack → Shelf (strict hierarchy)
3. **Inventory Tracking**: Track by item, shelf location, and batch/lot
4. **Transaction Types**:
   - `inbound`: Receiving goods (to_shelf_id only)
   - `outbound`: Issuing goods (from_shelf_id only)
   - `movement`: Moving between locations (from_shelf_id and to_shelf_id)
   - `adjustment`: Stock adjustments (corrections)
5. **Audit Trail**: All transactions recorded with user and timestamp
6. **Batch/Lot Tracking**: Support for batch numbers and expiry dates
7. **Role-Based Access**:
   - `admin`: Full access
   - `supervisor`: View reports, approve adjustments
   - `warehouse_staff`: Scan, receive, issue

## Key Features

- **Real-time Inventory**: Inventory table updated via triggers or application logic
- **Full Audit Trail**: Every transaction logged in stock_transactions
- **Flexible Location Management**: Support for multiple warehouses
- **Expiry Tracking**: Track expiry dates for perishable items
- **Batch/Lot Tracking**: Full traceability by batch number
- **User Attribution**: Track who performed each action
