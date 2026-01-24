from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import Optional
from car_data.db.models import Vehicle, FuelEconomy, SafetyNHTSA
from car_data.api.schemas import VehicleSummary, VehicleDetail
from car_data.api.deps import get_session

router = APIRouter(prefix="/vehicles", tags=["vehicles"])


@router.get("", response_model=list[VehicleSummary])
def list_vehicles(
    session: Session = Depends(get_session),
    year: Optional[int] = None,
    make: Optional[str] = None,
    model: Optional[str] = None,
    body_style: Optional[str] = None,
    powertrain: Optional[str] = Query(None, description="Comma-separated: ice,hybrid,phev,ev"),
    msrp_gte: Optional[int] = None,
    msrp_lte: Optional[int] = None,
    mpg_combined_gte: Optional[int] = None,
    mpg_combined_lte: Optional[int] = None,
    nhtsa_overall_gte: Optional[int] = None,
):
    query = session.query(Vehicle).options(
        joinedload(Vehicle.fuel_economy),
        joinedload(Vehicle.safety_nhtsa),
        joinedload(Vehicle.safety_iihs)
    )

    if year:
        query = query.filter(Vehicle.year == year)
    if make:
        query = query.filter(Vehicle.make == make)
    if model:
        query = query.filter(Vehicle.model == model)
    if body_style:
        query = query.filter(Vehicle.body_style == body_style)
    if powertrain:
        powertrains = [p.strip() for p in powertrain.split(",")]
        query = query.filter(Vehicle.powertrain.in_(powertrains))
    if msrp_gte:
        query = query.filter(Vehicle.msrp >= msrp_gte)
    if msrp_lte:
        query = query.filter(Vehicle.msrp <= msrp_lte)
    if mpg_combined_gte:
        query = query.join(FuelEconomy).filter(FuelEconomy.mpg_combined >= mpg_combined_gte)
    if mpg_combined_lte:
        query = query.join(FuelEconomy).filter(FuelEconomy.mpg_combined <= mpg_combined_lte)
    if nhtsa_overall_gte:
        query = query.join(SafetyNHTSA).filter(SafetyNHTSA.overall_rating >= nhtsa_overall_gte)

    vehicles = query.all()

    return [
        VehicleSummary(
            id=v.id,
            year=v.year,
            make=v.make,
            model=v.model,
            trim=v.trim,
            body_style=v.body_style,
            powertrain=v.powertrain,
            msrp=v.msrp,
            mpg_combined=v.fuel_economy.mpg_combined if v.fuel_economy else None,
            nhtsa_overall=v.safety_nhtsa.overall_rating if v.safety_nhtsa else None,
            iihs_top_safety_pick=v.safety_iihs.top_safety_pick if v.safety_iihs else None
        )
        for v in vehicles
    ]


@router.get("/{vehicle_id}", response_model=VehicleDetail)
def get_vehicle(vehicle_id: int, session: Session = Depends(get_session)):
    vehicle = session.query(Vehicle).options(
        joinedload(Vehicle.dimensions),
        joinedload(Vehicle.fuel_economy),
        joinedload(Vehicle.safety_nhtsa),
        joinedload(Vehicle.safety_iihs),
        joinedload(Vehicle.features)
    ).filter(Vehicle.id == vehicle_id).first()

    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    return vehicle
