import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import Session, sessionmaker
from car_data.db.models import Base, Vehicle, FuelEconomy, SafetyNHTSA
from car_data.api.main import create_app
from car_data.api.deps import get_session


@pytest.fixture
def client():
    # Use StaticPool to share the same connection for in-memory SQLite
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    TestSessionLocal = sessionmaker(bind=engine)

    # Seed test data
    with TestSessionLocal() as session:
        v1 = Vehicle(
            year=2024, make="Toyota", model="RAV4", trim="XLE",
            body_style="suv", powertrain="hybrid", msrp=35000
        )
        v1.fuel_economy = FuelEconomy(mpg_city=41, mpg_highway=38, mpg_combined=40)
        v1.safety_nhtsa = SafetyNHTSA(overall_rating=5)

        v2 = Vehicle(
            year=2024, make="Honda", model="CR-V", trim="EX",
            body_style="suv", powertrain="ice", msrp=32000
        )
        v2.fuel_economy = FuelEconomy(mpg_city=28, mpg_highway=34, mpg_combined=30)

        session.add_all([v1, v2])
        session.commit()

    app = create_app(engine)

    # Override the dependency for tests
    def override_get_session():
        session = TestSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_get_session

    return TestClient(app)


def test_list_vehicles(client):
    response = client.get("/vehicles")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_filter_by_powertrain(client):
    response = client.get("/vehicles?powertrain=hybrid")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["powertrain"] == "hybrid"


def test_filter_by_mpg(client):
    response = client.get("/vehicles?mpg_combined_gte=35")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["make"] == "Toyota"


def test_get_vehicle_detail(client):
    response = client.get("/vehicles/1")
    assert response.status_code == 200
    data = response.json()
    assert data["make"] == "Toyota"
    assert data["fuel_economy"]["mpg_combined"] == 40
