from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Integer, Float, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(primary_key=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    make: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    trim: Mapped[str] = mapped_column(String(100), nullable=False)
    body_style: Mapped[str] = mapped_column(String(20), nullable=False)
    powertrain: Mapped[str] = mapped_column(String(20), nullable=False)
    msrp: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    dimensions: Mapped[Optional["Dimensions"]] = relationship(back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    fuel_economy: Mapped[Optional["FuelEconomy"]] = relationship(back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    safety_nhtsa: Mapped[Optional["SafetyNHTSA"]] = relationship(back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    safety_iihs: Mapped[Optional["SafetyIIHS"]] = relationship(back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    features: Mapped[List["Feature"]] = relationship(back_populates="vehicle", cascade="all, delete-orphan")


class Dimensions(Base):
    __tablename__ = "dimensions"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), unique=True)
    length: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    width: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    height: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    wheelbase: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    curb_weight: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cargo_volume: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    cargo_volume_seats_down: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    passenger_volume: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ground_clearance: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="dimensions")


class FuelEconomy(Base):
    __tablename__ = "fuel_economy"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), unique=True)
    mpg_city: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpg_highway: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpg_combined: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpge_city: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpge_highway: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpge_combined: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    ev_range_miles: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    fuel_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    battery_capacity_kwh: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="fuel_economy")


class SafetyNHTSA(Base):
    __tablename__ = "safety_nhtsa"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), unique=True)
    overall_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    frontal_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    side_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rollover_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="safety_nhtsa")


class SafetyIIHS(Base):
    __tablename__ = "safety_iihs"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), unique=True)
    overall_rating: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    driver_front: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    passenger_front: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    side_impact: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    roof_strength: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    head_restraints: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    top_safety_pick: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="safety_iihs")


class Feature(Base):
    __tablename__ = "features"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    feature_name: Mapped[str] = mapped_column(String(100), nullable=False)
    standard_or_optional: Mapped[str] = mapped_column(String(20), nullable=False)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="features")
