from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DimensionsSchema(BaseModel):
    length: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    wheelbase: Optional[float] = None
    curb_weight: Optional[int] = None
    cargo_volume: Optional[float] = None
    cargo_volume_seats_down: Optional[float] = None
    passenger_volume: Optional[float] = None
    ground_clearance: Optional[float] = None

    class Config:
        from_attributes = True


class FuelEconomySchema(BaseModel):
    mpg_city: Optional[int] = None
    mpg_highway: Optional[int] = None
    mpg_combined: Optional[int] = None
    mpge_city: Optional[int] = None
    mpge_highway: Optional[int] = None
    mpge_combined: Optional[int] = None
    ev_range_miles: Optional[int] = None
    fuel_type: Optional[str] = None
    battery_capacity_kwh: Optional[float] = None

    class Config:
        from_attributes = True


class SafetyNHTSASchema(BaseModel):
    overall_rating: Optional[int] = None
    frontal_rating: Optional[int] = None
    side_rating: Optional[int] = None
    rollover_rating: Optional[int] = None

    class Config:
        from_attributes = True


class SafetyIIHSSchema(BaseModel):
    overall_rating: Optional[str] = None
    driver_front: Optional[str] = None
    passenger_front: Optional[str] = None
    side_impact: Optional[str] = None
    roof_strength: Optional[str] = None
    head_restraints: Optional[str] = None
    top_safety_pick: Optional[str] = None

    class Config:
        from_attributes = True


class FeatureSchema(BaseModel):
    feature_name: str
    standard_or_optional: str

    class Config:
        from_attributes = True


class VehicleSummary(BaseModel):
    id: int
    year: int
    make: str
    model: str
    trim: str
    body_style: str
    powertrain: str
    msrp: Optional[int] = None
    mpg_combined: Optional[int] = None
    nhtsa_overall: Optional[int] = None
    iihs_top_safety_pick: Optional[str] = None

    class Config:
        from_attributes = True


class VehicleDetail(BaseModel):
    id: int
    year: int
    make: str
    model: str
    trim: str
    body_style: str
    powertrain: str
    msrp: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    dimensions: Optional[DimensionsSchema] = None
    fuel_economy: Optional[FuelEconomySchema] = None
    safety_nhtsa: Optional[SafetyNHTSASchema] = None
    safety_iihs: Optional[SafetyIIHSSchema] = None
    features: list[FeatureSchema] = []

    class Config:
        from_attributes = True


class FilterRanges(BaseModel):
    years: list[int]
    makes: list[str]
    models: list[str]
    body_styles: list[str]
    powertrains: list[str]
    msrp_min: Optional[int] = None
    msrp_max: Optional[int] = None
    mpg_min: Optional[int] = None
    mpg_max: Optional[int] = None
