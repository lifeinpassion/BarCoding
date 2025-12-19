# Deployment Guide

## Prerequisites

### System Requirements
- Python 3.9 or higher
- PostgreSQL 12 or higher
- Node.js 18 or higher
- npm or yarn
- Git

### Required Software
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv postgresql postgresql-contrib nodejs npm

# macOS (using Homebrew)
brew install python@3.9 postgresql node
```

---

## Local Development Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd BarCoding
```

### 2. Database Setup

```bash
# Create PostgreSQL database
sudo -u postgres psql

# In PostgreSQL shell:
CREATE DATABASE warehouse_db;
CREATE USER warehouse_user WITH PASSWORD 'warehouse_pass';
GRANT ALL PRIVILEGES ON DATABASE warehouse_db TO warehouse_user;
\q
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env file with your database credentials
nano .env

# Run database migrations
alembic upgrade head

# Seed sample data (optional)
python scripts/seed_data.py

# Run backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### 4. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file (optional)
echo "VITE_API_URL=http://localhost:8000/api/v1" > .env

# Run development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

---

## Production Deployment

### Option 1: Docker Deployment (Recommended)

#### Create Docker Compose Configuration

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: warehouse_db
      POSTGRES_USER: warehouse_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U warehouse_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build: ./backend
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000
    environment:
      DATABASE_URL: postgresql://warehouse_user:${DB_PASSWORD}@postgres:5432/warehouse_db
      SECRET_KEY: ${SECRET_KEY}
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      VITE_API_URL: http://backend:8000/api/v1
    depends_on:
      - backend

volumes:
  postgres_data:
```

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run migrations and seed data
CMD alembic upgrade head && \
    python scripts/seed_data.py && \
    uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Create `frontend/Dockerfile`:

```dockerfile
FROM node:18-alpine

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy application code
COPY . .

# Build application
RUN npm run build

# Serve with a simple HTTP server
RUN npm install -g serve
CMD ["serve", "-s", "dist", "-l", "3000"]
```

Deploy with Docker Compose:

```bash
# Set environment variables
export DB_PASSWORD="your-secure-password"
export SECRET_KEY="your-secret-key"

# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Option 2: Traditional Server Deployment

#### Backend Deployment (using systemd)

1. **Install dependencies on server:**

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv postgresql nginx
```

2. **Setup application:**

```bash
# Create application directory
sudo mkdir -p /var/www/warehouse-system
sudo chown $USER:$USER /var/www/warehouse-system

# Copy files
cp -r backend /var/www/warehouse-system/

# Setup virtual environment
cd /var/www/warehouse-system/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Create systemd service** (`/etc/systemd/system/warehouse-api.service`):

```ini
[Unit]
Description=Warehouse Barcode System API
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/var/www/warehouse-system/backend
Environment="PATH=/var/www/warehouse-system/backend/venv/bin"
ExecStart=/var/www/warehouse-system/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000

[Install]
WantedBy=multi-user.target
```

4. **Enable and start service:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable warehouse-api
sudo systemctl start warehouse-api
sudo systemctl status warehouse-api
```

#### Frontend Deployment (Nginx)

1. **Build frontend:**

```bash
cd frontend
npm install
npm run build
```

2. **Configure Nginx** (`/etc/nginx/sites-available/warehouse-system`):

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    root /var/www/warehouse-system/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # API Proxy
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

3. **Enable site:**

```bash
sudo ln -s /etc/nginx/sites-available/warehouse-system /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## SSL/HTTPS Setup (Production)

### Using Let's Encrypt (Certbot)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## Database Backup

### Automated Backup Script

Create `/usr/local/bin/backup-warehouse-db.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/warehouse-db"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

pg_dump -U warehouse_user warehouse_db | gzip > $BACKUP_DIR/warehouse_db_$DATE.sql.gz

# Keep only last 30 days of backups
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

Add to crontab:

```bash
# Run daily at 2 AM
0 2 * * * /usr/local/bin/backup-warehouse-db.sh
```

---

## Monitoring and Logs

### View Application Logs

```bash
# Backend logs
sudo journalctl -u warehouse-api -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Docker logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

---

## Security Checklist

- [ ] Change default SECRET_KEY in production
- [ ] Use strong database passwords
- [ ] Enable SSL/HTTPS
- [ ] Configure firewall (ufw or iptables)
- [ ] Regular database backups
- [ ] Keep dependencies updated
- [ ] Implement rate limiting
- [ ] Review and restrict CORS origins
- [ ] Use environment variables for sensitive data
- [ ] Disable debug mode in production

---

## Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql -U warehouse_user -d warehouse_db -h localhost
```

### Backend Not Starting

```bash
# Check logs
sudo journalctl -u warehouse-api -n 50

# Test manually
cd /var/www/warehouse-system/backend
source venv/bin/activate
uvicorn app.main:app --reload
```

### Frontend Build Issues

```bash
# Clear cache and rebuild
cd frontend
rm -rf node_modules dist
npm install
npm run build
```

---

## Performance Optimization

### Database Optimization

```sql
-- Create additional indexes
CREATE INDEX idx_inventory_quantity ON inventory(quantity);
CREATE INDEX idx_transactions_date ON stock_transactions(performed_at DESC);

-- Analyze tables
ANALYZE items;
ANALYZE inventory;
ANALYZE stock_transactions;
```

### Backend Optimization

- Use Gunicorn with multiple workers
- Enable connection pooling
- Implement caching (Redis)
- Use CDN for static assets

### Frontend Optimization

- Enable gzip compression in Nginx
- Use CDN for static assets
- Implement lazy loading
- Optimize images

---

## Scaling Considerations

### Horizontal Scaling

1. **Load Balancer**: Use Nginx or HAProxy
2. **Multiple Backend Instances**: Deploy multiple API servers
3. **Database Read Replicas**: For read-heavy workloads
4. **Caching Layer**: Redis or Memcached
5. **Message Queue**: For background tasks (Celery + RabbitMQ)

### Vertical Scaling

- Increase server resources (CPU, RAM)
- Optimize database configuration
- Use faster storage (SSD)

---

## Support

For issues or questions:
- Check the README.md file
- Review API documentation at `/docs`
- Check application logs
- Contact the development team
