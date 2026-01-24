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
