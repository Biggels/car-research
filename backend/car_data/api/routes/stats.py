from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, distinct
from car_data.db.models import Vehicle, FuelEconomy
from car_data.api.schemas import FilterRanges
from car_data.api.deps import get_session

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/ranges", response_model=FilterRanges)
def get_filter_ranges(session: Session = Depends(get_session)):
    years = session.query(distinct(Vehicle.year)).order_by(Vehicle.year.desc()).all()
    makes = session.query(distinct(Vehicle.make)).order_by(Vehicle.make).all()
    models = session.query(distinct(Vehicle.model)).order_by(Vehicle.model).all()
    body_styles = session.query(distinct(Vehicle.body_style)).all()
    powertrains = session.query(distinct(Vehicle.powertrain)).all()

    msrp_range = session.query(func.min(Vehicle.msrp), func.max(Vehicle.msrp)).first()
    mpg_range = session.query(
        func.min(FuelEconomy.mpg_combined),
        func.max(FuelEconomy.mpg_combined)
    ).first()

    return FilterRanges(
        years=[y[0] for y in years],
        makes=[m[0] for m in makes],
        models=[m[0] for m in models],
        body_styles=[b[0] for b in body_styles],
        powertrains=[p[0] for p in powertrains],
        msrp_min=msrp_range[0] if msrp_range else None,
        msrp_max=msrp_range[1] if msrp_range else None,
        mpg_min=mpg_range[0] if mpg_range else None,
        mpg_max=mpg_range[1] if mpg_range else None
    )


@router.get("/distributions")
def get_distributions(session: Session = Depends(get_session)):
    # MPG by powertrain
    mpg_by_powertrain = session.query(
        Vehicle.powertrain,
        func.avg(FuelEconomy.mpg_combined).label("avg_mpg"),
        func.count(Vehicle.id).label("count")
    ).join(FuelEconomy).group_by(Vehicle.powertrain).all()

    # Count by make
    count_by_make = session.query(
        Vehicle.make,
        func.count(Vehicle.id).label("count")
    ).group_by(Vehicle.make).order_by(func.count(Vehicle.id).desc()).all()

    return {
        "mpg_by_powertrain": [
            {"powertrain": r[0], "avg_mpg": round(r[1], 1), "count": r[2]}
            for r in mpg_by_powertrain
        ],
        "count_by_make": [
            {"make": r[0], "count": r[1]}
            for r in count_by_make
        ]
    }
