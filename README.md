# F&G Warehouse Barcode Management System

A comprehensive barcode-driven warehouse inventory management system designed for efficient tracking, receiving, issuing, and managing inventory across multiple warehouse locations.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)
![React](https://img.shields.io/badge/React-18.2-blue.svg)

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [User Roles](#user-roles)
- [Usage Examples](#usage-examples)
- [Database Schema](#database-schema)
- [Development](#development)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

---

## Features

### Core Features

✅ **Barcode System**
- Support for Code 128 and QR Code formats
- Automatic barcode generation for new items
- Printable barcode labels
- USB scanner and mobile camera support

✅ **Inventory Management**
- Real-time inventory tracking
- Multi-location support (Warehouse → Zone → Rack → Shelf)
- Batch/lot tracking
- Expiry date management
- Stock level alerts

✅ **Warehouse Operations**
- **Inbound**: Goods receiving with barcode generation
- **Outbound**: Stock issue/dispatch
- **Movement**: Inter-location stock transfers
- Complete audit trail

✅ **Reporting & Analytics**
- Dashboard with key metrics
- Low stock alerts
- Expiry date warnings
- Transaction history
- Inventory valuation

✅ **User Management**
- Role-based access control (Admin, Supervisor, Warehouse Staff)
- Secure authentication (JWT)
- User activity tracking

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │Dashboard │  │Operations│  │Inventory │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└────────────────────┬────────────────────────────────────┘
                     │ REST API
┌────────────────────▼────────────────────────────────────┐
│                 Backend (FastAPI)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │   Auth   │  │ Business │  │ Barcode  │              │
│  │          │  │  Logic   │  │Generator │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└────────────────────┬────────────────────────────────────┘
                     │ SQLAlchemy ORM
┌────────────────────▼────────────────────────────────────┐
│              Database (PostgreSQL)                       │
│  ┌──────┐ ┌──────┐ ┌──────────┐ ┌──────────┐          │
│  │Users │ │Items │ │Inventory │ │Warehouse │          │
│  └──────┘ └──────┘ └──────────┘ └──────────┘          │
└─────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Backend
- **Framework**: FastAPI 0.109
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0
- **Authentication**: JWT (python-jose)
- **Barcode Generation**: python-barcode, qrcode
- **Migrations**: Alembic

### Frontend
- **Framework**: React 18.2
- **Build Tool**: Vite 5.0
- **HTTP Client**: Axios
- **Barcode Scanner**: html5-qrcode
- **Charts**: Recharts

### DevOps
- **Deployment**: Docker, Docker Compose
- **Web Server**: Nginx (production)
- **Process Manager**: Uvicorn, Systemd

---

## Quick Start

### Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Node.js 18+
- npm or yarn

### 1. Clone Repository

```bash
git clone <repository-url>
cd BarCoding
```

### 2. Setup Database

```bash
# Create PostgreSQL database
sudo -u postgres psql
CREATE DATABASE warehouse_db;
CREATE USER warehouse_user WITH PASSWORD 'warehouse_pass';
GRANT ALL PRIVILEGES ON DATABASE warehouse_db TO warehouse_user;
\q
```

### 3. Start Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
alembic upgrade head

# Seed sample data
python scripts/seed_data.py

# Start server
uvicorn app.main:app --reload
```

Backend will run at: `http://localhost:8000`
API Docs: `http://localhost:8000/docs`

### 4. Start Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will run at: `http://localhost:3000`

### 5. Login

Use these default credentials (created by seed script):

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Supervisor | supervisor | super123 |
| Warehouse Staff | staff1 | staff123 |

---

## Project Structure

```
BarCoding/
├── backend/
│   ├── app/
│   │   ├── api/              # API route handlers
│   │   │   ├── auth.py       # Authentication endpoints
│   │   │   ├── items.py      # Item management
│   │   │   ├── warehouses.py # Location management
│   │   │   ├── operations.py # Warehouse operations
│   │   │   └── inventory.py  # Inventory & reports
│   │   ├── core/             # Core utilities
│   │   │   ├── config.py     # Configuration
│   │   │   ├── security.py   # Security utilities
│   │   │   └── deps.py       # Dependencies
│   │   ├── db/               # Database
│   │   │   └── base.py       # Database connection
│   │   ├── models/           # SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── item.py
│   │   │   ├── warehouse.py
│   │   │   ├── inventory.py
│   │   │   └── transaction.py
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── utils/            # Utilities
│   │   │   └── barcode.py    # Barcode generation
│   │   └── main.py           # FastAPI app
│   ├── alembic/              # Database migrations
│   ├── scripts/
│   │   └── seed_data.py      # Sample data script
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Page components
│   │   │   ├── Login.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Operations.jsx
│   │   │   ├── Items.jsx
│   │   │   └── Inventory.jsx
│   │   ├── services/
│   │   │   └── api.js        # API client
│   │   ├── utils/
│   │   │   └── auth.js       # Auth utilities
│   │   ├── styles/
│   │   │   └── App.css
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── DATABASE_SCHEMA.md        # Database schema documentation
├── DEPLOYMENT.md             # Deployment guide
└── README.md                 # This file
```

---

## API Documentation

### Interactive API Documentation

Once the backend is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key API Endpoints

#### Authentication
```
POST   /api/v1/auth/login         # User login
GET    /api/v1/auth/me            # Get current user
POST   /api/v1/auth/register      # Register user
```

#### Items
```
GET    /api/v1/items/             # List items
POST   /api/v1/items/             # Create item
GET    /api/v1/items/{id}         # Get item
PUT    /api/v1/items/{id}         # Update item
GET    /api/v1/items/barcode/{bc} # Get item by barcode
GET    /api/v1/items/{id}/label   # Download barcode label
```

#### Operations
```
POST   /api/v1/operations/inbound   # Receive goods
POST   /api/v1/operations/outbound  # Issue goods
POST   /api/v1/operations/movement  # Move stock
POST   /api/v1/operations/scan      # Scan barcode
```

#### Inventory
```
GET    /api/v1/inventory/              # Inventory summary
GET    /api/v1/inventory/item/{id}    # Item inventory
GET    /api/v1/inventory/low-stock    # Low stock alerts
GET    /api/v1/inventory/expiring-soon # Expiring items
GET    /api/v1/inventory/transactions # Transaction history
GET    /api/v1/inventory/dashboard-stats # Dashboard stats
```

#### Warehouses
```
GET    /api/v1/warehouses/              # List warehouses
POST   /api/v1/warehouses/              # Create warehouse
GET    /api/v1/warehouses/{id}/zones   # List zones
POST   /api/v1/warehouses/zones         # Create zone
POST   /api/v1/warehouses/racks         # Create rack
POST   /api/v1/warehouses/shelves       # Create shelf
```

---

## User Roles

### Admin
- Full system access
- User management
- Warehouse configuration
- All operations

### Supervisor
- View all reports
- Approve stock adjustments
- Create/edit items
- Perform operations

### Warehouse Staff
- Scan barcodes
- Receive goods
- Issue goods
- Move stock
- View inventory

---

## Usage Examples

### Example 1: Receiving Goods

1. **Login** as warehouse staff
2. Navigate to **Operations** → **Receive Goods**
3. **Scan barcode** or enter manually
4. Select **destination shelf**
5. Enter **quantity**, **batch number**, **expiry date**
6. Add **reference number** (PO number)
7. Click **Receive Goods**

### Example 2: Issuing Goods

1. Navigate to **Operations** → **Issue Goods**
2. **Scan item barcode**
3. Select **source shelf**
4. Enter **quantity** to issue
5. Add **reference number** (delivery order)
6. Click **Issue Goods**

### Example 3: Stock Movement

1. Navigate to **Operations** → **Stock Movement**
2. **Scan item barcode**
3. Select **from shelf** (source)
4. Select **to shelf** (destination)
5. Enter **quantity** to move
6. Click **Move Stock**

### Example 4: Checking Low Stock

1. Navigate to **Dashboard**
2. View **Low Stock Alerts** section
3. Items below reorder level are highlighted
4. Click on item for details

---

## Database Schema

For detailed database schema information, see [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)

### Key Tables

- **users**: User accounts and roles
- **warehouses**: Warehouse master data
- **zones**: Zones within warehouses
- **racks**: Racks within zones
- **shelves**: Shelves within racks
- **items**: Item master data with barcodes
- **inventory**: Current stock levels by location
- **stock_transactions**: Complete audit trail

---

## Development

### Running Tests

```bash
cd backend
pytest

# With coverage
pytest --cov=app tests/
```

### Code Quality

```bash
# Format code
black app/
isort app/

# Lint
flake8 app/
pylint app/
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## Testing

### Manual Testing Workflow

1. **Create Test User**
   ```bash
   python scripts/seed_data.py
   ```

2. **Test Inbound Operation**
   - Login as staff1
   - Scan/enter item barcode
   - Receive goods to shelf
   - Verify inventory updated

3. **Test Outbound Operation**
   - Issue goods from shelf
   - Verify quantity deducted

4. **Test Reports**
   - Check dashboard stats
   - View low stock items
   - Check transaction history

### API Testing

Use the interactive API docs at `/docs` or use curl:

```bash
# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"

# Get items (with token)
curl -X GET "http://localhost:8000/api/v1/items/" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Deployment

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md)

### Quick Deploy with Docker

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## Barcode Integration

### USB Barcode Scanner

1. Connect USB scanner to computer
2. Scanner typically emulates keyboard input
3. Focus on barcode input field
4. Scan barcode - data auto-fills
5. Press Enter or click Scan

### Mobile Camera Scanning

The system supports camera-based scanning using html5-qrcode:
- Click "Use Camera" button
- Allow camera permissions
- Point camera at barcode
- System automatically detects and processes

---

## Security Features

- **JWT Authentication**: Secure token-based auth
- **Password Hashing**: bcrypt encryption
- **Role-Based Access**: Fine-grained permissions
- **SQL Injection Protection**: ORM-based queries
- **CORS Configuration**: Controlled origins
- **Input Validation**: Pydantic schemas
- **Audit Trail**: Complete transaction history

---

## Performance Optimization

- **Database Indexing**: Optimized queries
- **Connection Pooling**: Efficient DB connections
- **Lazy Loading**: Frontend code splitting
- **Caching**: API response caching
- **Compression**: gzip enabled

---

## Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.9+

# Check dependencies
pip list

# Check database connection
psql -U warehouse_user -d warehouse_db
```

### Frontend build errors
```bash
# Clear cache
rm -rf node_modules dist
npm install
npm run build
```

### Database migration issues
```bash
# Check migration status
alembic current

# Reset database (DEV only!)
alembic downgrade base
alembic upgrade head
```

---

## Roadmap

### Planned Features

- [ ] Offline mode with sync
- [ ] Mobile app (React Native)
- [ ] CSV import/export
- [ ] Advanced reporting
- [ ] ERP integration
- [ ] Multi-warehouse transfers
- [ ] Cycle counting
- [ ] RFID support

---

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Use ESLint for JavaScript
- Write tests for new features
- Update documentation
- Add inline comments

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

- FastAPI framework
- React community
- PostgreSQL database
- python-barcode library
- All open-source contributors

---

## Support

For support and questions:

- **Documentation**: Check `/docs` endpoint
- **Issues**: Open a GitHub issue
- **Email**: support@fng.com

---

## Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Operations
![Operations](docs/screenshots/operations.png)

### Inventory
![Inventory](docs/screenshots/inventory.png)

---

**Built with ❤️ for F&G Warehouse Management**
