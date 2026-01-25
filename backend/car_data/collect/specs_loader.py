"""
Vehicle specs loader from JSON file.
Since no free API provides comprehensive vehicle dimensions,
this loads from a manually-curated JSON file.
"""
import json
from pathlib import Path
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from car_data.db.models import Vehicle, Dimensions

DATA_FILE = Path(__file__).parent.parent.parent / "data" / "vehicle_specs.json"


class SpecsLoader:
    def __init__(self, engine: Engine):
        self.engine = engine

    def _normalize(self, s: str) -> str:
        """Normalize string for fuzzy matching."""
        return s.lower().replace("-", "").replace(" ", "")

    def load_from_json(self, json_path: Path = DATA_FILE) -> int:
        """Load vehicle specs from a JSON file."""
        if not json_path.exists():
            print(f"Specs file not found: {json_path}")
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
                    Vehicle.dimensions == None
                ).all()

                for vehicle in vehicles:
                    # Check if model contains the pattern
                    if model_pattern in self._normalize(vehicle.model):
                        dims = Dimensions(
                            vehicle_id=vehicle.id,
                            length=entry.get("length"),
                            width=entry.get("width"),
                            height=entry.get("height"),
                            wheelbase=entry.get("wheelbase"),
                            curb_weight=entry.get("curb_weight"),
                            cargo_volume=entry.get("cargo_volume"),
                            cargo_volume_seats_down=entry.get("cargo_volume_seats_down"),
                            passenger_volume=entry.get("passenger_volume"),
                            ground_clearance=entry.get("ground_clearance")
                        )
                        session.add(dims)
                        count += 1

            session.commit()

        return count
