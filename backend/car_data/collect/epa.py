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
