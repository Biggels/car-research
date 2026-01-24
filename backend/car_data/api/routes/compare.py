from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload
from car_data.db.models import Vehicle
from car_data.api.schemas import VehicleDetail
from car_data.api.deps import get_session

router = APIRouter(prefix="/vehicles/compare", tags=["compare"])


@router.get("", response_model=list[VehicleDetail])
def compare_vehicles(
    ids: str = Query(..., description="Comma-separated vehicle IDs"),
    session: Session = Depends(get_session)
):
    vehicle_ids = [int(id.strip()) for id in ids.split(",")]

    vehicles = session.query(Vehicle).options(
        joinedload(Vehicle.dimensions),
        joinedload(Vehicle.fuel_economy),
        joinedload(Vehicle.safety_nhtsa),
        joinedload(Vehicle.safety_iihs),
        joinedload(Vehicle.features)
    ).filter(Vehicle.id.in_(vehicle_ids)).all()

    # Sort by requested order
    id_to_vehicle = {v.id: v for v in vehicles}
    return [id_to_vehicle[vid] for vid in vehicle_ids if vid in id_to_vehicle]
