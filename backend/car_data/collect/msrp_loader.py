"""
MSRP loader from JSON file.
Since no free API provides MSRP data, this loads from a manually-curated JSON file.
Prices are base MSRP and applied to all trims of matching vehicles.
"""
import json
from pathlib import Path
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from car_data.db.models import Vehicle

DATA_FILE = Path(__file__).parent.parent.parent / "data" / "msrp_data.json"


class MSRPLoader:
    def __init__(self, engine: Engine):
        self.engine = engine

    def _normalize(self, s: str) -> str:
        """Normalize string for fuzzy matching."""
        return s.lower().replace("-", "").replace(" ", "")

    def load_from_json(self, json_path: Path = DATA_FILE) -> int:
        """Load MSRP data from a JSON file."""
        if not json_path.exists():
            print(f"MSRP file not found: {json_path}")
            return 0

        with open(json_path) as f:
            data = json.load(f)

        count = 0
        with Session(self.engine) as session:
            for entry in data:
                # Find all matching vehicles (fuzzy match on model name)
                model_pattern = self._normalize(entry["model"])
                vehicles = session.query(Vehicle).filter(
                    Vehicle.year == entry["year"],
                    Vehicle.make == entry["make"],
                    Vehicle.msrp == None
                ).all()

                for vehicle in vehicles:
                    # Check if model contains the pattern
                    if model_pattern in self._normalize(vehicle.model):
                        vehicle.msrp = entry["msrp"]
                        count += 1

            session.commit()

        return count
