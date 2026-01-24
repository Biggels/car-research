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
