import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from car_data.db.models import Base, Vehicle
from car_data.collect.epa_collector import EPACollector

@pytest.mark.asyncio
async def test_collect_single_vehicle():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    collector = EPACollector(engine)
    # Collect just one known vehicle for testing
    count = await collector.collect_vehicle(2024, "Toyota", "RAV4", limit=1)

    assert count >= 1

    with Session(engine) as session:
        vehicles = session.query(Vehicle).all()
        assert len(vehicles) >= 1
        vehicle = vehicles[0]
        assert vehicle.make == "Toyota"
        assert vehicle.model == "RAV4"
        assert vehicle.fuel_economy is not None
