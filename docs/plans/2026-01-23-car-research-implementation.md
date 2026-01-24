# Car Research Tool Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a car research tool that collects comprehensive vehicle data from public APIs, stores it in SQLite, and provides a React frontend for exploration, filtering, and comparison.

**Architecture:** Python backend with FastAPI for data collection scripts and REST API. SQLite database with normalized schema. React frontend with TanStack Table, Recharts, and shadcn/ui for interactive data exploration.

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy, httpx, SQLite | React 18, TypeScript, Vite, TanStack Table, Recharts, shadcn/ui, Tailwind CSS

---

## Phase 1: Project Setup

### Task 1.1: Initialize Backend Project

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/requirements.txt`
- Create: `backend/car_data/__init__.py`

**Step 1: Create backend directory structure**

```bash
mkdir -p backend/car_data/{collect,db,api/routes}
mkdir -p backend/data
mkdir -p backend/tests
```

**Step 2: Create pyproject.toml**

```toml
[project]
name = "car-data"
version = "0.1.0"
requires-python = ">=3.11"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
```

**Step 3: Create requirements.txt**

```
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
sqlalchemy>=2.0.0
httpx>=0.26.0
pydantic>=2.5.0
pytest>=7.4.0
pytest-asyncio>=0.23.0
```

**Step 4: Create package init files**

```bash
touch backend/car_data/__init__.py
touch backend/car_data/collect/__init__.py
touch backend/car_data/db/__init__.py
touch backend/car_data/api/__init__.py
touch backend/car_data/api/routes/__init__.py
touch backend/tests/__init__.py
```

**Step 5: Create virtual environment and install dependencies**

```bash
cd backend && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt
```

**Step 6: Commit**

```bash
git add backend/
git commit -m "feat: initialize backend project structure"
```

---

### Task 1.2: Initialize Frontend Project

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tsconfig.json`

**Step 1: Create React app with Vite**

```bash
cd frontend && npm create vite@latest . -- --template react-ts
```

**Step 2: Install dependencies**

```bash
npm install @tanstack/react-table recharts
npm install -D tailwindcss postcss autoprefixer @types/node
npx tailwindcss init -p
```

**Step 3: Initialize shadcn/ui**

```bash
npx shadcn@latest init
```

Select: TypeScript, Default style, Slate base color, CSS variables: yes

**Step 4: Add commonly needed shadcn components**

```bash
npx shadcn@latest add button card checkbox input label select slider table tabs
```

**Step 5: Verify dev server starts**

```bash
npm run dev
```

**Step 6: Commit**

```bash
git add frontend/
git commit -m "feat: initialize frontend with Vite, React, and shadcn/ui"
```

---

## Phase 2: Database Schema

### Task 2.1: Create SQLAlchemy Models

**Files:**
- Create: `backend/car_data/db/models.py`
- Create: `backend/car_data/db/database.py`
- Test: `backend/tests/test_models.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_models.py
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
```

**Step 2: Run test to verify it fails**

```bash
cd backend && source venv/bin/activate && pytest tests/test_models.py -v
```

Expected: FAIL with ModuleNotFoundError

**Step 3: Create database.py**

```python
# backend/car_data/db/database.py
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATA_DIR = Path(__file__).parent.parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

DATABASE_URL = f"sqlite:///{DATA_DIR}/cars.db"

def get_engine(url: str = DATABASE_URL):
    return create_engine(url, echo=False)

def get_session_factory(engine=None):
    if engine is None:
        engine = get_engine()
    return sessionmaker(bind=engine)
```

**Step 4: Create models.py**

```python
# backend/car_data/db/models.py
from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Integer, Float, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import enum

class Base(DeclarativeBase):
    pass

class BodyStyle(enum.Enum):
    HATCHBACK = "hatchback"
    SUV = "suv"

class Powertrain(enum.Enum):
    ICE = "ice"
    HYBRID = "hybrid"
    PHEV = "phev"
    EV = "ev"

class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(primary_key=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    make: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    trim: Mapped[str] = mapped_column(String(100), nullable=False)
    body_style: Mapped[str] = mapped_column(String(20), nullable=False)
    powertrain: Mapped[str] = mapped_column(String(20), nullable=False)
    msrp: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    dimensions: Mapped[Optional["Dimensions"]] = relationship(back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    fuel_economy: Mapped[Optional["FuelEconomy"]] = relationship(back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    safety_nhtsa: Mapped[Optional["SafetyNHTSA"]] = relationship(back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    safety_iihs: Mapped[Optional["SafetyIIHS"]] = relationship(back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    features: Mapped[List["Feature"]] = relationship(back_populates="vehicle", cascade="all, delete-orphan")

class Dimensions(Base):
    __tablename__ = "dimensions"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), unique=True)
    length: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    width: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    height: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    wheelbase: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    curb_weight: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cargo_volume: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    cargo_volume_seats_down: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    passenger_volume: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ground_clearance: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="dimensions")

class FuelEconomy(Base):
    __tablename__ = "fuel_economy"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), unique=True)
    mpg_city: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpg_highway: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpg_combined: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpge_city: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpge_highway: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mpge_combined: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    ev_range_miles: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    fuel_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    battery_capacity_kwh: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="fuel_economy")

class SafetyNHTSA(Base):
    __tablename__ = "safety_nhtsa"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), unique=True)
    overall_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    frontal_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    side_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rollover_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="safety_nhtsa")

class SafetyIIHS(Base):
    __tablename__ = "safety_iihs"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), unique=True)
    overall_rating: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    driver_front: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    passenger_front: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    side_impact: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    roof_strength: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    head_restraints: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    top_safety_pick: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="safety_iihs")

class Feature(Base):
    __tablename__ = "features"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    feature_name: Mapped[str] = mapped_column(String(100), nullable=False)
    standard_or_optional: Mapped[str] = mapped_column(String(20), nullable=False)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="features")
```

**Step 5: Run test to verify it passes**

```bash
cd backend && pytest tests/test_models.py -v
```

Expected: PASS

**Step 6: Commit**

```bash
git add backend/car_data/db/ backend/tests/
git commit -m "feat: add SQLAlchemy models for vehicle data"
```

---

## Phase 3: Data Collection - EPA Fuel Economy

### Task 3.1: EPA API Client

**Files:**
- Create: `backend/car_data/collect/epa.py`
- Test: `backend/tests/test_epa.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_epa.py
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
```

**Step 2: Run test to verify it fails**

```bash
cd backend && pytest tests/test_epa.py -v
```

Expected: FAIL with ModuleNotFoundError

**Step 3: Implement EPA client**

```python
# backend/car_data/collect/epa.py
import httpx
from typing import Optional

BASE_URL = "https://www.fueleconomy.gov/ws/rest"

class EPAClient:
    def __init__(self):
        self.base_url = BASE_URL

    async def _get(self, path: str) -> dict | list | None:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}{path}",
                headers={"Accept": "application/json"},
                timeout=30.0
            )
            if response.status_code == 200:
                return response.json()
            return None

    async def get_makes(self, year: int) -> list[str]:
        """Get all makes for a given year."""
        data = await self._get(f"/vehicle/menu/make?year={year}")
        if data and "menuItem" in data:
            items = data["menuItem"]
            # API returns single item as dict, multiple as list
            if isinstance(items, dict):
                return [items["text"]]
            return [item["text"] for item in items]
        return []

    async def get_models(self, year: int, make: str) -> list[str]:
        """Get all models for a given year and make."""
        data = await self._get(f"/vehicle/menu/model?year={year}&make={make}")
        if data and "menuItem" in data:
            items = data["menuItem"]
            if isinstance(items, dict):
                return [items["text"]]
            return [item["text"] for item in items]
        return []

    async def get_vehicle_options(self, year: int, make: str, model: str) -> list[dict]:
        """Get all trim/engine options for a vehicle."""
        data = await self._get(f"/vehicle/menu/options?year={year}&make={make}&model={model}")
        if data and "menuItem" in data:
            items = data["menuItem"]
            if isinstance(items, dict):
                return [{"id": items["value"], "text": items["text"]}]
            return [{"id": item["value"], "text": item["text"]} for item in items]
        return []

    async def get_vehicle_details(self, vehicle_id: int) -> Optional[dict]:
        """Get full details for a specific vehicle by ID."""
        return await self._get(f"/vehicle/{vehicle_id}")
```

**Step 4: Run test to verify it passes**

```bash
cd backend && pytest tests/test_epa.py -v
```

Expected: PASS (requires internet)

**Step 5: Commit**

```bash
git add backend/car_data/collect/epa.py backend/tests/test_epa.py
git commit -m "feat: add EPA fuel economy API client"
```

---

### Task 3.2: EPA Data Collector

**Files:**
- Create: `backend/car_data/collect/epa_collector.py`
- Test: `backend/tests/test_epa_collector.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_epa_collector.py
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
```

**Step 2: Run test to verify it fails**

```bash
cd backend && pytest tests/test_epa_collector.py -v
```

Expected: FAIL with ModuleNotFoundError

**Step 3: Implement collector**

```python
# backend/car_data/collect/epa_collector.py
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from car_data.db.models import Vehicle, FuelEconomy
from car_data.collect.epa import EPAClient

class EPACollector:
    def __init__(self, engine: Engine):
        self.engine = engine
        self.client = EPAClient()

    def _parse_powertrain(self, details: dict) -> str:
        """Determine powertrain type from EPA data."""
        fuel_type = details.get("fuelType", "").lower()
        fuel_type2 = details.get("fuelType2", "").lower()

        if "electricity" in fuel_type and not fuel_type2:
            return "ev"
        if "electricity" in fuel_type2 or "plug-in" in fuel_type.lower():
            return "phev"
        if "hybrid" in details.get("atvType", "").lower():
            return "hybrid"
        return "ice"

    def _parse_body_style(self, details: dict) -> str:
        """Determine body style from EPA data."""
        vehicle_class = details.get("VClass", "").lower()
        if "suv" in vehicle_class or "utility" in vehicle_class:
            return "suv"
        if "hatchback" in vehicle_class or "wagon" in vehicle_class:
            return "hatchback"
        # Default to suv for our focused dataset
        return "suv"

    async def collect_vehicle(self, year: int, make: str, model: str, limit: int | None = None) -> int:
        """Collect all trims for a specific vehicle."""
        options = await self.client.get_vehicle_options(year, make, model)

        if limit:
            options = options[:limit]

        count = 0
        for option in options:
            details = await self.client.get_vehicle_details(int(option["id"]))
            if not details:
                continue

            with Session(self.engine) as session:
                vehicle = Vehicle(
                    year=year,
                    make=make,
                    model=model,
                    trim=option["text"],
                    body_style=self._parse_body_style(details),
                    powertrain=self._parse_powertrain(details),
                    msrp=None  # EPA doesn't provide MSRP
                )

                vehicle.fuel_economy = FuelEconomy(
                    mpg_city=details.get("city08"),
                    mpg_highway=details.get("highway08"),
                    mpg_combined=details.get("comb08"),
                    mpge_city=details.get("cityE") if details.get("cityE") else None,
                    mpge_highway=details.get("highwayE") if details.get("highwayE") else None,
                    mpge_combined=details.get("combE") if details.get("combE") else None,
                    ev_range_miles=details.get("range") if details.get("range") else None,
                    fuel_type=details.get("fuelType"),
                    battery_capacity_kwh=None  # Not in EPA data
                )

                session.add(vehicle)
                session.commit()
                count += 1

        return count

    async def collect_all(self, years: list[int], makes: list[str] | None = None) -> int:
        """Collect all vehicles for given years, optionally filtered by makes."""
        total = 0
        for year in years:
            year_makes = makes or await self.client.get_makes(year)
            for make in year_makes:
                models = await self.client.get_models(year, make)
                for model in models:
                    count = await self.collect_vehicle(year, make, model)
                    total += count
                    print(f"Collected {count} trims for {year} {make} {model}")
        return total
```

**Step 4: Run test to verify it passes**

```bash
cd backend && pytest tests/test_epa_collector.py -v
```

Expected: PASS

**Step 5: Commit**

```bash
git add backend/car_data/collect/epa_collector.py backend/tests/test_epa_collector.py
git commit -m "feat: add EPA data collector"
```

---

## Phase 4: Data Collection - NHTSA Safety Ratings

### Task 4.1: NHTSA API Client

**Files:**
- Create: `backend/car_data/collect/nhtsa.py`
- Test: `backend/tests/test_nhtsa.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_nhtsa.py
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
```

**Step 2: Run test to verify it fails**

```bash
cd backend && pytest tests/test_nhtsa.py -v
```

Expected: FAIL

**Step 3: Implement NHTSA client**

```python
# backend/car_data/collect/nhtsa.py
import httpx
from typing import Optional

BASE_URL = "https://api.nhtsa.gov/SafetyRatings"

class NHTSAClient:
    def __init__(self):
        self.base_url = BASE_URL

    async def _get(self, path: str) -> dict | None:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}{path}",
                timeout=30.0
            )
            if response.status_code == 200:
                return response.json()
            return None

    async def get_model_years(self) -> list[int]:
        """Get available model years."""
        data = await self._get("/modelyear")
        if data and "Results" in data:
            return [int(r["ModelYear"]) for r in data["Results"]]
        return []

    async def get_makes(self, year: int) -> list[str]:
        """Get makes for a model year."""
        data = await self._get(f"/modelyear/{year}")
        if data and "Results" in data:
            return [r["Make"] for r in data["Results"]]
        return []

    async def get_models(self, year: int, make: str) -> list[str]:
        """Get models for a year and make."""
        data = await self._get(f"/modelyear/{year}/make/{make}")
        if data and "Results" in data:
            return [r["Model"] for r in data["Results"]]
        return []

    async def get_vehicle_variants(self, year: int, make: str, model: str) -> list[dict]:
        """Get tested vehicle variants with their IDs."""
        data = await self._get(f"/modelyear/{year}/make/{make}/model/{model}")
        if data and "Results" in data:
            return data["Results"]
        return []

    async def get_safety_ratings(self, vehicle_id: int) -> Optional[dict]:
        """Get detailed safety ratings for a vehicle ID."""
        data = await self._get(f"/VehicleId/{vehicle_id}")
        if data and "Results" in data and len(data["Results"]) > 0:
            return data["Results"][0]
        return None
```

**Step 4: Run test to verify it passes**

```bash
cd backend && pytest tests/test_nhtsa.py -v
```

Expected: PASS

**Step 5: Commit**

```bash
git add backend/car_data/collect/nhtsa.py backend/tests/test_nhtsa.py
git commit -m "feat: add NHTSA safety ratings API client"
```

---

### Task 4.2: NHTSA Data Enricher

**Files:**
- Create: `backend/car_data/collect/nhtsa_enricher.py`
- Test: `backend/tests/test_nhtsa_enricher.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_nhtsa_enricher.py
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
```

**Step 2: Run test to verify it fails**

```bash
cd backend && pytest tests/test_nhtsa_enricher.py -v
```

Expected: FAIL

**Step 3: Implement enricher**

```python
# backend/car_data/collect/nhtsa_enricher.py
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from car_data.db.models import Vehicle, SafetyNHTSA
from car_data.collect.nhtsa import NHTSAClient

class NHTSAEnricher:
    def __init__(self, engine: Engine):
        self.engine = engine
        self.client = NHTSAClient()

    def _parse_rating(self, value) -> int | None:
        """Parse rating value, returning None for 'Not Rated'."""
        if value is None or value == "Not Rated":
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None

    async def enrich_vehicle(self, vehicle_id: int) -> bool:
        """Add NHTSA safety ratings to a vehicle."""
        with Session(self.engine) as session:
            vehicle = session.get(Vehicle, vehicle_id)
            if not vehicle:
                return False

            # Find matching NHTSA vehicle
            variants = await self.client.get_vehicle_variants(
                vehicle.year, vehicle.make, vehicle.model
            )

            if not variants:
                return False

            # Use first variant (could improve matching logic)
            nhtsa_id = variants[0]["VehicleId"]
            ratings = await self.client.get_safety_ratings(nhtsa_id)

            if not ratings:
                return False

            safety = SafetyNHTSA(
                vehicle_id=vehicle_id,
                overall_rating=self._parse_rating(ratings.get("OverallRating")),
                frontal_rating=self._parse_rating(ratings.get("OverallFrontCrashRating")),
                side_rating=self._parse_rating(ratings.get("OverallSideCrashRating")),
                rollover_rating=self._parse_rating(ratings.get("RolloverRating"))
            )

            session.add(safety)
            session.commit()
            return True

    async def enrich_all(self) -> int:
        """Enrich all vehicles that don't have NHTSA ratings."""
        count = 0
        with Session(self.engine) as session:
            vehicles = session.query(Vehicle).filter(
                Vehicle.safety_nhtsa == None
            ).all()
            vehicle_ids = [v.id for v in vehicles]

        for vid in vehicle_ids:
            if await self.enrich_vehicle(vid):
                count += 1

        return count
```

**Step 4: Run test to verify it passes**

```bash
cd backend && pytest tests/test_nhtsa_enricher.py -v
```

Expected: PASS

**Step 5: Commit**

```bash
git add backend/car_data/collect/nhtsa_enricher.py backend/tests/test_nhtsa_enricher.py
git commit -m "feat: add NHTSA safety data enricher"
```

---

## Phase 5: Data Collection - IIHS Safety Ratings

### Task 5.1: IIHS Data Approach

**Note:** IIHS does not provide a public API. Options:
1. Manual data entry from iihs.org/ratings
2. Web scraping (check ToS first)
3. Register at techdata.iihs.org for data access

**Files:**
- Create: `backend/car_data/collect/iihs.py`
- Create: `backend/data/iihs_ratings.json` (manual data file)

**Step 1: Create IIHS data loader for manual JSON input**

```python
# backend/car_data/collect/iihs.py
import json
from pathlib import Path
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from car_data.db.models import Vehicle, SafetyIIHS

DATA_FILE = Path(__file__).parent.parent.parent / "data" / "iihs_ratings.json"

class IIHSLoader:
    def __init__(self, engine: Engine):
        self.engine = engine

    def load_from_json(self, json_path: Path = DATA_FILE) -> int:
        """Load IIHS ratings from a JSON file."""
        if not json_path.exists():
            return 0

        with open(json_path) as f:
            data = json.load(f)

        count = 0
        with Session(self.engine) as session:
            for entry in data:
                # Find matching vehicle
                vehicle = session.query(Vehicle).filter(
                    Vehicle.year == entry["year"],
                    Vehicle.make == entry["make"],
                    Vehicle.model == entry["model"]
                ).first()

                if not vehicle or vehicle.safety_iihs is not None:
                    continue

                safety = SafetyIIHS(
                    vehicle_id=vehicle.id,
                    overall_rating=entry.get("overall_rating"),
                    driver_front=entry.get("driver_front"),
                    passenger_front=entry.get("passenger_front"),
                    side_impact=entry.get("side_impact"),
                    roof_strength=entry.get("roof_strength"),
                    head_restraints=entry.get("head_restraints"),
                    top_safety_pick=entry.get("top_safety_pick")
                )
                session.add(safety)
                count += 1

            session.commit()

        return count
```

**Step 2: Create sample IIHS data file**

```json
// backend/data/iihs_ratings.json
[
  {
    "year": 2024,
    "make": "Toyota",
    "model": "RAV4",
    "overall_rating": "Good",
    "driver_front": "Good",
    "passenger_front": "Good",
    "side_impact": "Good",
    "roof_strength": "Good",
    "head_restraints": "Good",
    "top_safety_pick": "TSP+"
  }
]
```

**Step 3: Commit**

```bash
git add backend/car_data/collect/iihs.py backend/data/iihs_ratings.json
git commit -m "feat: add IIHS data loader for manual JSON input"
```

---

## Phase 6: CLI for Data Collection

### Task 6.1: Create CLI Entry Point

**Files:**
- Create: `backend/car_data/cli.py`

**Step 1: Implement CLI**

```python
# backend/car_data/cli.py
import asyncio
import argparse
from car_data.db.database import get_engine
from car_data.db.models import Base
from car_data.collect.epa_collector import EPACollector
from car_data.collect.nhtsa_enricher import NHTSAEnricher
from car_data.collect.iihs import IIHSLoader

# Target vehicles for our focused dataset
TARGET_VEHICLES = {
    "compact_suv": [
        ("Toyota", "RAV4"),
        ("Honda", "CR-V"),
        ("Mazda", "CX-5"),
        ("Subaru", "Forester"),
        ("Hyundai", "Tucson"),
        ("Kia", "Sportage"),
        ("Ford", "Escape"),
        ("Chevrolet", "Equinox"),
        ("Nissan", "Rogue"),
        ("Volkswagen", "Tiguan"),
    ],
    "hatchback": [
        ("Toyota", "Corolla Hatchback"),
        ("Honda", "Civic Hatchback"),
        ("Mazda", "Mazda3"),
        ("Volkswagen", "Golf"),
        ("Hyundai", "Elantra GT"),
        ("Kia", "Forte5"),
        ("Subaru", "Impreza"),
    ]
}

async def collect_epa(years: list[int]):
    engine = get_engine()
    Base.metadata.create_all(engine)
    collector = EPACollector(engine)

    total = 0
    for category, vehicles in TARGET_VEHICLES.items():
        for make, model in vehicles:
            for year in years:
                try:
                    count = await collector.collect_vehicle(year, make, model)
                    print(f"  {year} {make} {model}: {count} trims")
                    total += count
                except Exception as e:
                    print(f"  {year} {make} {model}: Error - {e}")

    print(f"\nTotal vehicles collected: {total}")

async def enrich_nhtsa():
    engine = get_engine()
    enricher = NHTSAEnricher(engine)
    count = await enricher.enrich_all()
    print(f"Enriched {count} vehicles with NHTSA ratings")

def load_iihs():
    engine = get_engine()
    loader = IIHSLoader(engine)
    count = loader.load_from_json()
    print(f"Loaded {count} IIHS ratings")

def main():
    parser = argparse.ArgumentParser(description="Car data collection CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # collect command
    collect_parser = subparsers.add_parser("collect", help="Collect data from EPA")
    collect_parser.add_argument("--years", type=int, nargs="+", default=[2023, 2024, 2025])

    # enrich command
    subparsers.add_parser("enrich-nhtsa", help="Add NHTSA safety ratings")

    # iihs command
    subparsers.add_parser("load-iihs", help="Load IIHS ratings from JSON")

    # all command
    all_parser = subparsers.add_parser("all", help="Run all collection steps")
    all_parser.add_argument("--years", type=int, nargs="+", default=[2023, 2024, 2025])

    args = parser.parse_args()

    if args.command == "collect":
        asyncio.run(collect_epa(args.years))
    elif args.command == "enrich-nhtsa":
        asyncio.run(enrich_nhtsa())
    elif args.command == "load-iihs":
        load_iihs()
    elif args.command == "all":
        asyncio.run(collect_epa(args.years))
        asyncio.run(enrich_nhtsa())
        load_iihs()

if __name__ == "__main__":
    main()
```

**Step 2: Test CLI works**

```bash
cd backend && python -m car_data.cli collect --years 2024
```

**Step 3: Commit**

```bash
git add backend/car_data/cli.py
git commit -m "feat: add CLI for data collection"
```

---

## Phase 7: FastAPI Backend

### Task 7.1: Pydantic Schemas

**Files:**
- Create: `backend/car_data/api/schemas.py`

**Step 1: Define response schemas**

```python
# backend/car_data/api/schemas.py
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
```

**Step 2: Commit**

```bash
git add backend/car_data/api/schemas.py
git commit -m "feat: add Pydantic schemas for API responses"
```

---

### Task 7.2: Vehicles Route

**Files:**
- Create: `backend/car_data/api/routes/vehicles.py`
- Test: `backend/tests/test_api_vehicles.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_api_vehicles.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from car_data.db.models import Base, Vehicle, FuelEconomy, SafetyNHTSA
from car_data.api.main import create_app

@pytest.fixture
def client():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    # Seed test data
    with Session(engine) as session:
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
```

**Step 2: Run test to verify it fails**

```bash
cd backend && pytest tests/test_api_vehicles.py -v
```

Expected: FAIL

**Step 3: Implement vehicles route**

```python
# backend/car_data/api/routes/vehicles.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import Optional
from car_data.db.models import Vehicle, FuelEconomy, SafetyNHTSA
from car_data.api.schemas import VehicleSummary, VehicleDetail

router = APIRouter(prefix="/vehicles", tags=["vehicles"])

def get_session():
    # This will be overridden by dependency injection
    raise NotImplementedError("Session dependency not configured")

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
```

**Step 4: Create main app**

```python
# backend/car_data/api/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker
from car_data.db.database import get_engine
from car_data.api.routes import vehicles

def create_app(engine: Engine = None) -> FastAPI:
    if engine is None:
        engine = get_engine()

    SessionLocal = sessionmaker(bind=engine)

    def get_session():
        session = SessionLocal()
        try:
            yield session
        finally:
            session.close()

    app = FastAPI(title="Car Research API")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],  # Vite dev server
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Override the dependency
    vehicles.get_session = get_session
    app.include_router(vehicles.router)

    return app

app = create_app()
```

**Step 5: Run tests**

```bash
cd backend && pytest tests/test_api_vehicles.py -v
```

Expected: PASS

**Step 6: Commit**

```bash
git add backend/car_data/api/
git commit -m "feat: add vehicles API endpoints"
```

---

### Task 7.3: Compare and Stats Routes

**Files:**
- Create: `backend/car_data/api/routes/compare.py`
- Create: `backend/car_data/api/routes/stats.py`

**Step 1: Implement compare route**

```python
# backend/car_data/api/routes/compare.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload
from car_data.db.models import Vehicle
from car_data.api.schemas import VehicleDetail
from car_data.api.routes.vehicles import get_session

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
```

**Step 2: Implement stats route**

```python
# backend/car_data/api/routes/stats.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, distinct
from car_data.db.models import Vehicle, FuelEconomy
from car_data.api.schemas import FilterRanges
from car_data.api.routes.vehicles import get_session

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
        msrp_min=msrp_range[0],
        msrp_max=msrp_range[1],
        mpg_min=mpg_range[0],
        mpg_max=mpg_range[1]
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
```

**Step 3: Register routes in main.py**

Update `backend/car_data/api/main.py` to include:

```python
from car_data.api.routes import vehicles, compare, stats

# In create_app():
compare.get_session = get_session
stats.get_session = get_session
app.include_router(compare.router)
app.include_router(stats.router)
```

**Step 4: Commit**

```bash
git add backend/car_data/api/routes/
git commit -m "feat: add compare and stats API endpoints"
```

---

## Phase 8: Frontend Implementation

### Task 8.1: API Client

**Files:**
- Create: `frontend/src/lib/api.ts`
- Create: `frontend/src/lib/types.ts`

**Step 1: Create types**

```typescript
// frontend/src/lib/types.ts
export interface VehicleSummary {
  id: number;
  year: number;
  make: string;
  model: string;
  trim: string;
  body_style: string;
  powertrain: string;
  msrp: number | null;
  mpg_combined: number | null;
  nhtsa_overall: number | null;
  iihs_top_safety_pick: string | null;
}

export interface Dimensions {
  length: number | null;
  width: number | null;
  height: number | null;
  wheelbase: number | null;
  curb_weight: number | null;
  cargo_volume: number | null;
  cargo_volume_seats_down: number | null;
  passenger_volume: number | null;
  ground_clearance: number | null;
}

export interface FuelEconomy {
  mpg_city: number | null;
  mpg_highway: number | null;
  mpg_combined: number | null;
  mpge_city: number | null;
  mpge_highway: number | null;
  mpge_combined: number | null;
  ev_range_miles: number | null;
  fuel_type: string | null;
  battery_capacity_kwh: number | null;
}

export interface SafetyNHTSA {
  overall_rating: number | null;
  frontal_rating: number | null;
  side_rating: number | null;
  rollover_rating: number | null;
}

export interface SafetyIIHS {
  overall_rating: string | null;
  top_safety_pick: string | null;
}

export interface VehicleDetail extends VehicleSummary {
  dimensions: Dimensions | null;
  fuel_economy: FuelEconomy | null;
  safety_nhtsa: SafetyNHTSA | null;
  safety_iihs: SafetyIIHS | null;
}

export interface FilterRanges {
  years: number[];
  makes: string[];
  models: string[];
  body_styles: string[];
  powertrains: string[];
  msrp_min: number | null;
  msrp_max: number | null;
  mpg_min: number | null;
  mpg_max: number | null;
}

export interface VehicleFilters {
  year?: number;
  make?: string;
  model?: string;
  body_style?: string;
  powertrain?: string[];
  msrp_gte?: number;
  msrp_lte?: number;
  mpg_combined_gte?: number;
  nhtsa_overall_gte?: number;
}
```

**Step 2: Create API client**

```typescript
// frontend/src/lib/api.ts
import type { VehicleSummary, VehicleDetail, FilterRanges, VehicleFilters } from './types';

const API_BASE = 'http://localhost:8000';

export async function getVehicles(filters: VehicleFilters = {}): Promise<VehicleSummary[]> {
  const params = new URLSearchParams();

  if (filters.year) params.set('year', String(filters.year));
  if (filters.make) params.set('make', filters.make);
  if (filters.model) params.set('model', filters.model);
  if (filters.body_style) params.set('body_style', filters.body_style);
  if (filters.powertrain?.length) params.set('powertrain', filters.powertrain.join(','));
  if (filters.msrp_gte) params.set('msrp_gte', String(filters.msrp_gte));
  if (filters.msrp_lte) params.set('msrp_lte', String(filters.msrp_lte));
  if (filters.mpg_combined_gte) params.set('mpg_combined_gte', String(filters.mpg_combined_gte));
  if (filters.nhtsa_overall_gte) params.set('nhtsa_overall_gte', String(filters.nhtsa_overall_gte));

  const url = `${API_BASE}/vehicles${params.toString() ? '?' + params.toString() : ''}`;
  const response = await fetch(url);
  return response.json();
}

export async function getVehicle(id: number): Promise<VehicleDetail> {
  const response = await fetch(`${API_BASE}/vehicles/${id}`);
  return response.json();
}

export async function compareVehicles(ids: number[]): Promise<VehicleDetail[]> {
  const response = await fetch(`${API_BASE}/vehicles/compare?ids=${ids.join(',')}`);
  return response.json();
}

export async function getFilterRanges(): Promise<FilterRanges> {
  const response = await fetch(`${API_BASE}/stats/ranges`);
  return response.json();
}

export async function getDistributions(): Promise<{
  mpg_by_powertrain: { powertrain: string; avg_mpg: number; count: number }[];
  count_by_make: { make: string; count: number }[];
}> {
  const response = await fetch(`${API_BASE}/stats/distributions`);
  return response.json();
}
```

**Step 3: Commit**

```bash
git add frontend/src/lib/
git commit -m "feat: add API client and TypeScript types"
```

---

### Task 8.2: Vehicle Table Component

**Files:**
- Create: `frontend/src/components/VehicleTable.tsx`

**Step 1: Implement table**

```typescript
// frontend/src/components/VehicleTable.tsx
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  getFilteredRowModel,
  flexRender,
  createColumnHelper,
  SortingState,
} from '@tanstack/react-table';
import { useState } from 'react';
import type { VehicleSummary } from '@/lib/types';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Checkbox } from '@/components/ui/checkbox';

const columnHelper = createColumnHelper<VehicleSummary>();

interface VehicleTableProps {
  vehicles: VehicleSummary[];
  selectedIds: number[];
  onSelectionChange: (ids: number[]) => void;
  onVehicleClick: (id: number) => void;
}

export function VehicleTable({ vehicles, selectedIds, onSelectionChange, onVehicleClick }: VehicleTableProps) {
  const [sorting, setSorting] = useState<SortingState>([]);

  const columns = [
    columnHelper.display({
      id: 'select',
      header: () => null,
      cell: ({ row }) => (
        <Checkbox
          checked={selectedIds.includes(row.original.id)}
          onCheckedChange={(checked) => {
            if (checked) {
              onSelectionChange([...selectedIds, row.original.id].slice(0, 4));
            } else {
              onSelectionChange(selectedIds.filter(id => id !== row.original.id));
            }
          }}
        />
      ),
    }),
    columnHelper.accessor('year', { header: 'Year' }),
    columnHelper.accessor('make', { header: 'Make' }),
    columnHelper.accessor('model', { header: 'Model' }),
    columnHelper.accessor('trim', { header: 'Trim' }),
    columnHelper.accessor('powertrain', {
      header: 'Powertrain',
      cell: (info) => info.getValue().toUpperCase()
    }),
    columnHelper.accessor('msrp', {
      header: 'MSRP',
      cell: (info) => info.getValue() ? `$${info.getValue()?.toLocaleString()}` : '—'
    }),
    columnHelper.accessor('mpg_combined', {
      header: 'MPG',
      cell: (info) => info.getValue() ?? '—'
    }),
    columnHelper.accessor('nhtsa_overall', {
      header: 'Safety',
      cell: (info) => info.getValue() ? `${info.getValue()}★` : '—'
    }),
  ];

  const table = useReactTable({
    data: vehicles,
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  });

  return (
    <Table>
      <TableHeader>
        {table.getHeaderGroups().map(headerGroup => (
          <TableRow key={headerGroup.id}>
            {headerGroup.headers.map(header => (
              <TableHead
                key={header.id}
                onClick={header.column.getToggleSortingHandler()}
                className="cursor-pointer select-none"
              >
                {flexRender(header.column.columnDef.header, header.getContext())}
                {{
                  asc: ' ↑',
                  desc: ' ↓',
                }[header.column.getIsSorted() as string] ?? null}
              </TableHead>
            ))}
          </TableRow>
        ))}
      </TableHeader>
      <TableBody>
        {table.getRowModel().rows.map(row => (
          <TableRow
            key={row.id}
            onClick={() => onVehicleClick(row.original.id)}
            className="cursor-pointer hover:bg-muted"
          >
            {row.getVisibleCells().map(cell => (
              <TableCell key={cell.id} onClick={e => cell.column.id === 'select' && e.stopPropagation()}>
                {flexRender(cell.column.columnDef.cell, cell.getContext())}
              </TableCell>
            ))}
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
```

**Step 2: Commit**

```bash
git add frontend/src/components/VehicleTable.tsx
git commit -m "feat: add VehicleTable component with sorting and selection"
```

---

### Task 8.3: Filter Panel Component

**Files:**
- Create: `frontend/src/components/FilterPanel.tsx`

**Step 1: Implement filters**

```typescript
// frontend/src/components/FilterPanel.tsx
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { Slider } from '@/components/ui/slider';
import type { FilterRanges, VehicleFilters } from '@/lib/types';

interface FilterPanelProps {
  ranges: FilterRanges;
  filters: VehicleFilters;
  onFiltersChange: (filters: VehicleFilters) => void;
}

export function FilterPanel({ ranges, filters, onFiltersChange }: FilterPanelProps) {
  const powertrains = ['ice', 'hybrid', 'phev', 'ev'];

  return (
    <div className="space-y-6 p-4">
      <div>
        <Label>Year</Label>
        <Select
          value={filters.year?.toString() ?? ''}
          onValueChange={(v) => onFiltersChange({ ...filters, year: v ? Number(v) : undefined })}
        >
          <SelectTrigger>
            <SelectValue placeholder="All years" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="">All years</SelectItem>
            {ranges.years.map(year => (
              <SelectItem key={year} value={year.toString()}>{year}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div>
        <Label>Make</Label>
        <Select
          value={filters.make ?? ''}
          onValueChange={(v) => onFiltersChange({ ...filters, make: v || undefined })}
        >
          <SelectTrigger>
            <SelectValue placeholder="All makes" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="">All makes</SelectItem>
            {ranges.makes.map(make => (
              <SelectItem key={make} value={make}>{make}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div>
        <Label>Powertrain</Label>
        <div className="space-y-2 mt-2">
          {powertrains.map(pt => (
            <div key={pt} className="flex items-center gap-2">
              <Checkbox
                id={pt}
                checked={filters.powertrain?.includes(pt) ?? false}
                onCheckedChange={(checked) => {
                  const current = filters.powertrain ?? [];
                  const updated = checked
                    ? [...current, pt]
                    : current.filter(p => p !== pt);
                  onFiltersChange({ ...filters, powertrain: updated.length ? updated : undefined });
                }}
              />
              <label htmlFor={pt} className="text-sm">{pt.toUpperCase()}</label>
            </div>
          ))}
        </div>
      </div>

      {ranges.mpg_min && ranges.mpg_max && (
        <div>
          <Label>Min MPG: {filters.mpg_combined_gte ?? ranges.mpg_min}</Label>
          <Slider
            min={ranges.mpg_min}
            max={ranges.mpg_max}
            step={1}
            value={[filters.mpg_combined_gte ?? ranges.mpg_min]}
            onValueChange={([v]) => onFiltersChange({ ...filters, mpg_combined_gte: v })}
            className="mt-2"
          />
        </div>
      )}

      <div>
        <Label>Min Safety Rating</Label>
        <Select
          value={filters.nhtsa_overall_gte?.toString() ?? ''}
          onValueChange={(v) => onFiltersChange({ ...filters, nhtsa_overall_gte: v ? Number(v) : undefined })}
        >
          <SelectTrigger>
            <SelectValue placeholder="Any rating" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="">Any rating</SelectItem>
            {[5, 4, 3].map(rating => (
              <SelectItem key={rating} value={rating.toString()}>{rating}+ stars</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
    </div>
  );
}
```

**Step 2: Commit**

```bash
git add frontend/src/components/FilterPanel.tsx
git commit -m "feat: add FilterPanel component"
```

---

### Task 8.4: Compare View Component

**Files:**
- Create: `frontend/src/components/CompareView.tsx`

**Step 1: Implement comparison view**

```typescript
// frontend/src/components/CompareView.tsx
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { VehicleDetail } from '@/lib/types';

interface CompareViewProps {
  vehicles: VehicleDetail[];
}

function CompareRow({ label, values }: { label: string; values: (string | number | null)[] }) {
  return (
    <tr className="border-b">
      <td className="py-2 font-medium text-muted-foreground">{label}</td>
      {values.map((value, i) => (
        <td key={i} className="py-2 text-center">{value ?? '—'}</td>
      ))}
    </tr>
  );
}

export function CompareView({ vehicles }: CompareViewProps) {
  if (vehicles.length === 0) {
    return <p className="text-muted-foreground">Select vehicles to compare (up to 4)</p>;
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Comparison</CardTitle>
      </CardHeader>
      <CardContent>
        <table className="w-full">
          <thead>
            <tr className="border-b">
              <th className="py-2 text-left"></th>
              {vehicles.map(v => (
                <th key={v.id} className="py-2 text-center">
                  {v.year} {v.make} {v.model}
                  <br />
                  <span className="text-sm font-normal text-muted-foreground">{v.trim}</span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <CompareRow
              label="MSRP"
              values={vehicles.map(v => v.msrp ? `$${v.msrp.toLocaleString()}` : null)}
            />
            <CompareRow
              label="Powertrain"
              values={vehicles.map(v => v.powertrain.toUpperCase())}
            />
            <CompareRow
              label="MPG Combined"
              values={vehicles.map(v => v.fuel_economy?.mpg_combined)}
            />
            <CompareRow
              label="MPG City"
              values={vehicles.map(v => v.fuel_economy?.mpg_city)}
            />
            <CompareRow
              label="MPG Highway"
              values={vehicles.map(v => v.fuel_economy?.mpg_highway)}
            />
            <CompareRow
              label="NHTSA Overall"
              values={vehicles.map(v => v.safety_nhtsa?.overall_rating ? `${v.safety_nhtsa.overall_rating}★` : null)}
            />
            <CompareRow
              label="IIHS Top Safety Pick"
              values={vehicles.map(v => v.safety_iihs?.top_safety_pick)}
            />
            <CompareRow
              label="Cargo Volume (cu ft)"
              values={vehicles.map(v => v.dimensions?.cargo_volume)}
            />
            <CompareRow
              label="Cargo (seats down)"
              values={vehicles.map(v => v.dimensions?.cargo_volume_seats_down)}
            />
          </tbody>
        </table>
      </CardContent>
    </Card>
  );
}
```

**Step 2: Commit**

```bash
git add frontend/src/components/CompareView.tsx
git commit -m "feat: add CompareView component"
```

---

### Task 8.5: Charts Component

**Files:**
- Create: `frontend/src/components/Charts.tsx`

**Step 1: Implement charts**

```typescript
// frontend/src/components/Charts.tsx
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ScatterChart, Scatter, ZAxis } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { VehicleSummary } from '@/lib/types';

interface ChartsProps {
  vehicles: VehicleSummary[];
  distributions: {
    mpg_by_powertrain: { powertrain: string; avg_mpg: number; count: number }[];
    count_by_make: { make: string; count: number }[];
  } | null;
}

const POWERTRAIN_COLORS: Record<string, string> = {
  ice: '#6b7280',
  hybrid: '#22c55e',
  phev: '#3b82f6',
  ev: '#a855f7',
};

export function Charts({ vehicles, distributions }: ChartsProps) {
  // Prepare scatter plot data: price vs MPG
  const scatterData = vehicles
    .filter(v => v.msrp && v.mpg_combined)
    .map(v => ({
      x: v.msrp!,
      y: v.mpg_combined!,
      name: `${v.year} ${v.make} ${v.model}`,
      powertrain: v.powertrain,
    }));

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Price vs. Fuel Economy</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={400}>
            <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 60 }}>
              <CartesianGrid />
              <XAxis
                type="number"
                dataKey="x"
                name="MSRP"
                tickFormatter={(v) => `$${(v/1000).toFixed(0)}k`}
              />
              <YAxis type="number" dataKey="y" name="MPG" />
              <Tooltip
                formatter={(value, name) => {
                  if (name === 'MSRP') return `$${Number(value).toLocaleString()}`;
                  return value;
                }}
              />
              {Object.entries(POWERTRAIN_COLORS).map(([pt, color]) => (
                <Scatter
                  key={pt}
                  name={pt.toUpperCase()}
                  data={scatterData.filter(d => d.powertrain === pt)}
                  fill={color}
                />
              ))}
              <Legend />
            </ScatterChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {distributions && (
        <>
          <Card>
            <CardHeader>
              <CardTitle>Average MPG by Powertrain</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={distributions.mpg_by_powertrain}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="powertrain" tickFormatter={(v) => v.toUpperCase()} />
                  <YAxis />
                  <Tooltip />
                  <Bar
                    dataKey="avg_mpg"
                    fill="#3b82f6"
                    label={{ position: 'top' }}
                  />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Vehicles by Make</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={distributions.count_by_make} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" />
                  <YAxis dataKey="make" type="category" width={80} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#22c55e" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
```

**Step 2: Commit**

```bash
git add frontend/src/components/Charts.tsx
git commit -m "feat: add Charts component with scatter and bar charts"
```

---

### Task 8.6: Main Browse Page

**Files:**
- Modify: `frontend/src/App.tsx`

**Step 1: Implement main page**

```typescript
// frontend/src/App.tsx
import { useEffect, useState } from 'react';
import { VehicleTable } from '@/components/VehicleTable';
import { FilterPanel } from '@/components/FilterPanel';
import { CompareView } from '@/components/CompareView';
import { Charts } from '@/components/Charts';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { getVehicles, getFilterRanges, compareVehicles, getDistributions } from '@/lib/api';
import type { VehicleSummary, VehicleDetail, FilterRanges, VehicleFilters } from '@/lib/types';

function App() {
  const [vehicles, setVehicles] = useState<VehicleSummary[]>([]);
  const [ranges, setRanges] = useState<FilterRanges | null>(null);
  const [filters, setFilters] = useState<VehicleFilters>({});
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [compareData, setCompareData] = useState<VehicleDetail[]>([]);
  const [distributions, setDistributions] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getFilterRanges(), getDistributions()])
      .then(([rangesData, distData]) => {
        setRanges(rangesData);
        setDistributions(distData);
      });
  }, []);

  useEffect(() => {
    setLoading(true);
    getVehicles(filters)
      .then(setVehicles)
      .finally(() => setLoading(false));
  }, [filters]);

  useEffect(() => {
    if (selectedIds.length > 0) {
      compareVehicles(selectedIds).then(setCompareData);
    } else {
      setCompareData([]);
    }
  }, [selectedIds]);

  const handleVehicleClick = (id: number) => {
    // Could open a detail modal here
    console.log('Vehicle clicked:', id);
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="container mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold">Car Research</h1>
        </div>
      </header>

      <div className="container mx-auto px-4 py-6">
        <div className="flex gap-6">
          {/* Sidebar */}
          <aside className="w-64 shrink-0">
            {ranges && (
              <FilterPanel
                ranges={ranges}
                filters={filters}
                onFiltersChange={setFilters}
              />
            )}
          </aside>

          {/* Main content */}
          <main className="flex-1">
            <Tabs defaultValue="table">
              <div className="flex justify-between items-center mb-4">
                <TabsList>
                  <TabsTrigger value="table">Table</TabsTrigger>
                  <TabsTrigger value="compare">Compare ({selectedIds.length})</TabsTrigger>
                  <TabsTrigger value="charts">Charts</TabsTrigger>
                </TabsList>

                {selectedIds.length > 0 && (
                  <Button variant="outline" onClick={() => setSelectedIds([])}>
                    Clear Selection
                  </Button>
                )}
              </div>

              <TabsContent value="table">
                {loading ? (
                  <p>Loading...</p>
                ) : (
                  <>
                    <p className="text-sm text-muted-foreground mb-2">
                      {vehicles.length} vehicles found
                    </p>
                    <VehicleTable
                      vehicles={vehicles}
                      selectedIds={selectedIds}
                      onSelectionChange={setSelectedIds}
                      onVehicleClick={handleVehicleClick}
                    />
                  </>
                )}
              </TabsContent>

              <TabsContent value="compare">
                <CompareView vehicles={compareData} />
              </TabsContent>

              <TabsContent value="charts">
                <Charts vehicles={vehicles} distributions={distributions} />
              </TabsContent>
            </Tabs>
          </main>
        </div>
      </div>
    </div>
  );
}

export default App;
```

**Step 2: Commit**

```bash
git add frontend/src/App.tsx
git commit -m "feat: implement main Browse page with tabs"
```

---

## Phase 9: Integration & Polish

### Task 9.1: Add Path Aliases

**Files:**
- Modify: `frontend/vite.config.ts`
- Modify: `frontend/tsconfig.json`

**Step 1: Update vite.config.ts**

```typescript
import path from 'path';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
});
```

**Step 2: Update tsconfig.json paths**

Add to compilerOptions:
```json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"]
    }
  }
}
```

**Step 3: Commit**

```bash
git add frontend/vite.config.ts frontend/tsconfig.json
git commit -m "chore: configure path aliases"
```

---

### Task 9.2: Update README

**Files:**
- Modify: `README.md`

**Step 1: Write usage documentation**

```markdown
# Car Research

A tool to research and compare cars using data from EPA, NHTSA, and IIHS.

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Collect Data

```bash
cd backend
source venv/bin/activate

# Collect all data
python -m car_data.cli all --years 2023 2024 2025

# Or step by step:
python -m car_data.cli collect --years 2024
python -m car_data.cli enrich-nhtsa
python -m car_data.cli load-iihs
```

## Run

Terminal 1 (API):
```bash
cd backend
source venv/bin/activate
uvicorn car_data.api.main:app --reload
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

Open http://localhost:5173

## Features

- Browse vehicles with filtering by year, make, powertrain, MPG, safety rating
- Sort by any column
- Select up to 4 vehicles for side-by-side comparison
- Charts: Price vs MPG scatter plot, MPG by powertrain, vehicle counts by make
```

**Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add setup and usage instructions"
```

---

## Summary

This plan builds the car research tool in 9 phases:

1. **Project Setup** - Initialize Python and React projects
2. **Database Schema** - SQLAlchemy models for vehicles, dimensions, fuel economy, safety
3. **EPA Collection** - API client and collector for fuel economy data
4. **NHTSA Collection** - API client and enricher for safety ratings
5. **IIHS Collection** - JSON loader for manual IIHS data entry
6. **CLI** - Command-line interface for data collection
7. **FastAPI Backend** - REST API with filtering, comparison, statistics
8. **Frontend** - React app with table, filters, comparison, charts
9. **Integration** - Polish and documentation

Each task includes tests, implementation, and commits. Total estimated tasks: ~20 discrete commits.
