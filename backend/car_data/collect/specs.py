"""
Vehicle specs collector using NHTSA VPIC API.
https://vpic.nhtsa.dot.gov/api/
"""
import httpx
from typing import Optional

BASE_URL = "https://vpic.nhtsa.dot.gov/api"


class VPICClient:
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

    async def decode_vin(self, vin: str) -> Optional[dict]:
        """Decode a VIN to get vehicle specs."""
        data = await self._get(f"/vehicles/DecodeVin/{vin}?format=json")
        if data and "Results" in data:
            # Convert list of {Variable, Value} to dict
            return {r["Variable"]: r["Value"] for r in data["Results"] if r["Value"]}
        return None

    async def get_models_for_make_year(self, make: str, year: int) -> list[dict]:
        """Get models for a make and year."""
        data = await self._get(f"/vehicles/GetModelsForMakeYear/make/{make}/modelyear/{year}?format=json")
        if data and "Results" in data:
            return data["Results"]
        return []

    async def get_vehicle_types_for_make(self, make: str) -> list[dict]:
        """Get vehicle types for a make."""
        data = await self._get(f"/vehicles/GetVehicleTypesForMake/{make}?format=json")
        if data and "Results" in data:
            return data["Results"]
        return []
