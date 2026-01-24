import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from car_data.db.models import Base, Vehicle, SafetyNHTSA
from car_data.collect.nhtsa_enricher import NHTSAEnricher

@pytest.mark.asyncio
async def test_enrich_vehicle_with_safety():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    # Create a vehicle to enrich
    with Session(engine) as session:
        vehicle = Vehicle(
            year=2024,
            make="Toyota",
            model="RAV4",
            trim="XLE",
            body_style="suv",
            powertrain="ice"
        )
        session.add(vehicle)
        session.commit()
        vehicle_id = vehicle.id

    enricher = NHTSAEnricher(engine)
    enriched = await enricher.enrich_vehicle(vehicle_id)

    assert enriched is True

    with Session(engine) as session:
        vehicle = session.get(Vehicle, vehicle_id)
        assert vehicle.safety_nhtsa is not None
        # Rating should be 1-5 or None if not rated
        if vehicle.safety_nhtsa.overall_rating is not None:
            assert 1 <= vehicle.safety_nhtsa.overall_rating <= 5
