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
