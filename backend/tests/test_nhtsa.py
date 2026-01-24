import pytest
from car_data.collect.nhtsa import NHTSAClient

@pytest.mark.asyncio
async def test_get_vehicle_variants():
    client = NHTSAClient()
    variants = await client.get_vehicle_variants(2024, "Toyota", "RAV4")
    assert isinstance(variants, list)
    assert len(variants) > 0
    assert "VehicleId" in variants[0]

@pytest.mark.asyncio
async def test_get_safety_ratings():
    client = NHTSAClient()
    variants = await client.get_vehicle_variants(2024, "Toyota", "RAV4")
    if len(variants) > 0:
        vehicle_id = variants[0]["VehicleId"]
        ratings = await client.get_safety_ratings(vehicle_id)
        assert ratings is not None
        # Should have overall rating field
        assert "OverallRating" in ratings or "Overall Rating" in str(ratings)
