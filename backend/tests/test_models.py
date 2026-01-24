import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from car_data.db.models import Base, Vehicle, Dimensions, FuelEconomy, SafetyNHTSA, SafetyIIHS, Feature
from car_data.db.database import get_engine

def test_create_vehicle_with_all_relations():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        vehicle = Vehicle(
            year=2024,
            make="Toyota",
            model="RAV4",
            trim="XLE Premium",
            body_style="suv",
            powertrain="hybrid",
            msrp=35000
        )
        vehicle.dimensions = Dimensions(
            length=180.9,
            width=73.0,
            height=67.1,
            wheelbase=105.9,
            curb_weight=4235,
            cargo_volume=37.6,
            cargo_volume_seats_down=69.8,
            passenger_volume=98.9,
            ground_clearance=8.4
        )
        vehicle.fuel_economy = FuelEconomy(
            mpg_city=41,
            mpg_highway=38,
            mpg_combined=40,
            fuel_type="regular"
        )
        vehicle.safety_nhtsa = SafetyNHTSA(
            overall_rating=5,
            frontal_rating=4,
            side_rating=5,
            rollover_rating=4
        )
        vehicle.safety_iihs = SafetyIIHS(
            overall_rating="Good",
            top_safety_pick="TSP+"
        )
        vehicle.features.append(Feature(
            feature_name="blind_spot_monitoring",
            standard_or_optional="standard"
        ))

        session.add(vehicle)
        session.commit()

        assert vehicle.id is not None
        assert vehicle.dimensions.cargo_volume == 37.6
        assert vehicle.fuel_economy.mpg_combined == 40
        assert vehicle.safety_nhtsa.overall_rating == 5
        assert vehicle.safety_iihs.top_safety_pick == "TSP+"
        assert len(vehicle.features) == 1
