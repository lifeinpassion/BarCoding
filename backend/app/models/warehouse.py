"""
Warehouse location hierarchy models.
Includes Warehouse, Zone, Rack, and Shelf models.
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Warehouse(Base):
    """Warehouse master data model."""

    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    address = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    zones = relationship("Zone", back_populates="warehouse", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Warehouse(id={self.id}, code='{self.code}', name='{self.name}')>"


class Zone(Base):
    """Zone within a warehouse."""

    __tablename__ = "zones"
    __table_args__ = (UniqueConstraint('warehouse_id', 'code', name='uq_zone_warehouse_code'),)

    id = Column(Integer, primary_key=True, index=True)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(20), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    warehouse = relationship("Warehouse", back_populates="zones")
    racks = relationship("Rack", back_populates="zone", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Zone(id={self.id}, code='{self.code}', name='{self.name}')>"


class Rack(Base):
    """Rack within a zone."""

    __tablename__ = "racks"
    __table_args__ = (UniqueConstraint('zone_id', 'code', name='uq_rack_zone_code'),)

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("zones.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(20), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    zone = relationship("Zone", back_populates="racks")
    shelves = relationship("Shelf", back_populates="rack", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Rack(id={self.id}, code='{self.code}', name='{self.name}')>"


class Shelf(Base):
    """Shelf within a rack - the most granular storage location."""

    __tablename__ = "shelves"
    __table_args__ = (UniqueConstraint('rack_id', 'code', name='uq_shelf_rack_code'),)

    id = Column(Integer, primary_key=True, index=True)
    rack_id = Column(Integer, ForeignKey("racks.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(20), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    rack = relationship("Rack", back_populates="shelves")
    inventory = relationship("Inventory", back_populates="shelf")

    def __repr__(self):
        return f"<Shelf(id={self.id}, code='{self.code}', name='{self.name}')>"
