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

    async def collect_vehicle_fuzzy(self, year: int, make: str, model_pattern: str) -> int:
        """Collect all trims for vehicles matching a model pattern."""
        all_models = await self.client.get_models(year, make)
        # Find models that contain the pattern (case-insensitive)
        pattern_lower = model_pattern.lower().replace("-", "").replace(" ", "")
        matching_models = [
            m for m in all_models
            if pattern_lower in m.lower().replace("-", "").replace(" ", "")
        ]

        total = 0
        for model in matching_models:
            count = await self.collect_vehicle(year, make, model)
            total += count
        return total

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
