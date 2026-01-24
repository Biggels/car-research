import pytest
from car_data.collect.epa import EPAClient

@pytest.mark.asyncio
async def test_get_makes_for_year():
    client = EPAClient()
    makes = await client.get_makes(2024)
    assert isinstance(makes, list)
    assert len(makes) > 0
    assert "Toyota" in makes or "TOYOTA" in [m.upper() for m in makes]

@pytest.mark.asyncio
async def test_get_models_for_make():
    client = EPAClient()
    models = await client.get_models(2024, "Toyota")
    assert isinstance(models, list)
    assert len(models) > 0

@pytest.mark.asyncio
async def test_get_vehicle_options():
    client = EPAClient()
    options = await client.get_vehicle_options(2024, "Toyota", "RAV4")
    assert isinstance(options, list)
    # Each option should have an id and text description
    if len(options) > 0:
        assert "id" in options[0]
        assert "text" in options[0]

@pytest.mark.asyncio
async def test_get_vehicle_details():
    client = EPAClient()
    # First get a valid vehicle ID
    options = await client.get_vehicle_options(2024, "Toyota", "RAV4")
    if len(options) > 0:
        vehicle_id = options[0]["id"]
        details = await client.get_vehicle_details(vehicle_id)
        assert details is not None
        assert "city08" in details or "comb08" in details  # MPG fields
