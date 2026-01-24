# Car Research Tool

A tool to collect, store, and explore comprehensive car data for evaluating purchase options. Focuses on new compact SUVs and hatchbacks (2023-2025) across ICE, hybrid, and EV powertrains.

## Features

- Browse vehicles with filtering by year, make, powertrain, MPG, and safety rating
- Compare up to 4 vehicles side-by-side
- Visualize data with charts (price vs MPG, average MPG by powertrain)
- Data from EPA fuel economy and NHTSA safety ratings

## Quick Start

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Collect some vehicle data
python -m car_data.cli collect --years 2024

# Add safety ratings
python -m car_data.cli enrich-nhtsa

# Start the API server
uvicorn car_data.api.main:app --reload
```

The API runs at http://localhost:8000

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The app runs at http://localhost:5173

## CLI Commands

```bash
# Collect vehicle data from EPA
python -m car_data.cli collect --years 2023 2024 2025

# Add NHTSA safety ratings to collected vehicles
python -m car_data.cli enrich-nhtsa

# Load IIHS ratings from JSON file
python -m car_data.cli load-iihs

# Run all collection steps
python -m car_data.cli all --years 2024
```

## API Endpoints

- `GET /vehicles` - List vehicles with optional filters
- `GET /vehicles/{id}` - Get vehicle details
- `GET /vehicles/compare?ids=1,2,3` - Compare vehicles side-by-side
- `GET /stats/ranges` - Get min/max values for filters
- `GET /stats/distributions` - Get chart data

## Tech Stack

**Backend:** Python, FastAPI, SQLAlchemy, SQLite

**Frontend:** React, TypeScript, Vite, TanStack Table, Recharts, Tailwind CSS, shadcn/ui

**Data Sources:**
- EPA Fuel Economy API (fueleconomy.gov)
- NHTSA Safety Ratings API
- IIHS ratings (manual JSON entry)
