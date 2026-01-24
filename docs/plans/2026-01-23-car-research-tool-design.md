# Car Research Tool Design

## Overview

A tool to collect, store, and explore comprehensive car data for evaluating purchase options. Focuses on new compact SUVs and hatchbacks (2023-2025) across ICE, hybrid, and EV powertrains.

## Data Sources

### Primary Sources

1. **EPA Fuel Economy API** (fueleconomy.gov) - MPG/MPGe ratings, CO2 emissions, fuel costs, EV range
2. **NHTSA Vehicle API** - safety ratings (crash tests), recalls, complaints
3. **IIHS** - additional safety ratings, Top Safety Pick status
4. **Back4App Vehicle Database or CarQuery API** - general specs (dimensions, engine, transmission, weight)

### Supplemental Sources

- Manufacturer spec sheets (scrape or manual entry for gaps)

## Tech Stack

- **Backend:** Python + FastAPI
- **Database:** SQLite
- **Frontend:** React + TanStack Table + Recharts + shadcn/ui
- **Data collection:** Semi-automated Python scripts with CLI

## Data Schema

### Core Tables

**vehicles**
- id, year, make, model, trim
- body_style (hatchback, suv)
- powertrain (ice, hybrid, phev, ev)
- msrp
- created_at, updated_at

**dimensions**
- vehicle_id (FK)
- length, width, height, wheelbase (inches)
- curb_weight (lbs)
- cargo_volume, cargo_volume_seats_down (cu ft)
- passenger_volume (cu ft)
- ground_clearance (inches)

**fuel_economy**
- vehicle_id (FK)
- mpg_city, mpg_highway, mpg_combined (ICE/hybrid)
- mpge_city, mpge_highway, mpge_combined (EV/PHEV)
- ev_range_miles
- fuel_type, battery_capacity_kwh

**safety_nhtsa**
- vehicle_id (FK)
- overall_rating, frontal_rating, side_rating, rollover_rating (1-5)

**safety_iihs**
- vehicle_id (FK)
- overall_rating (Good/Acceptable/Marginal/Poor)
- driver_front, passenger_front, side_impact, roof_strength, head_restraints
- top_safety_pick (none, TSP, TSP+)

**features**
- vehicle_id (FK)
- feature_name (e.g., "blind_spot_monitoring", "adaptive_cruise")
- standard_or_optional

### Derived Stats

Computed at query time or as views:
- cargo_volume / total_volume (cargo percentage)
- msrp / cargo_volume (dollars per cubic foot)
- Combined safety score (normalized across NHTSA + IIHS)

## Backend API

### Structure

```
car_data/
├── collect/           # data collection scripts
│   ├── epa.py
│   ├── nhtsa.py
│   ├── iihs.py
│   └── specs.py
├── db/
│   ├── models.py      # SQLAlchemy models
│   ├── database.py
│   └── seed.py
├── api/
│   ├── main.py        # FastAPI app
│   ├── routes/
│   │   ├── vehicles.py
│   │   ├── compare.py
│   │   └── stats.py
│   └── schemas.py     # Pydantic models
└── cli.py
```

### Endpoints

- `GET /vehicles` - list with filtering (body_style, powertrain, year, price range, min safety rating)
- `GET /vehicles/{id}` - full detail for one vehicle
- `GET /vehicles/compare?ids=1,2,3` - side-by-side data
- `GET /stats/ranges` - min/max values for filter UI
- `GET /stats/distributions` - data for charts

### Filtering

Query params with operators: `?mpg_combined_gte=30&msrp_lte=40000&powertrain=hybrid,ev`

## Frontend

### Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── VehicleTable/
│   │   ├── FilterPanel/
│   │   ├── CompareDrawer/
│   │   ├── VehicleCard/
│   │   └── Charts/
│   ├── pages/
│   │   ├── Browse.tsx
│   │   ├── Compare.tsx
│   │   └── Vehicle.tsx
│   ├── hooks/
│   │   └── useVehicles.ts
│   └── lib/
│       └── api.ts
```

### Features

**Browse page:**
- Left sidebar: filter panel (checkboxes, range sliders, safety minimums)
- Center: sortable table view or card grid toggle
- Row selection for comparison (up to 4 vehicles)
- Click row for full detail slide-out

**Charts:**
- Scatter plot: price vs. MPG/range, colored by powertrain
- Bar charts: cargo space by model, safety ratings
- Radar chart: multi-vehicle comparison across dimensions

### Libraries

- TanStack Table for data tables
- Recharts for visualizations
- shadcn/ui for UI components

## Project Structure

```
car-research/
├── backend/
│   ├── car_data/
│   ├── data/              # SQLite db + raw JSON cache
│   ├── pyproject.toml
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── docs/
│   └── plans/
└── README.md
```

## Development Workflow

1. **Collect data:** `cd backend && python -m car_data.cli collect --year 2024`
2. **Run API:** `cd backend && uvicorn car_data.api.main:app --reload`
3. **Run frontend:** `cd frontend && npm run dev`
4. **Refresh data:** re-run collection scripts

## Initial Scope

- Years: 2023, 2024, 2025
- Body styles: compact SUV, hatchback
- Powertrains: ICE, hybrid, PHEV, EV
- Estimated ~150-250 vehicle trims
