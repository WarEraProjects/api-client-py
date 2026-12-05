from __future__ import annotations

from ..models.country import Country, CountryUnrest, StrategicResourceBonuses
from ._base import BaseResource


class CountryResource(BaseResource):
    """
    Endpoints:
      • country.getCountryById
      • country.getAllCountries
      • country.getStrategicResourceBonuses
      • country.getUnrestData
    """

    async def get(self, country_id: str) -> Country:
        """Get a single country by ID."""
        raw = await self._get("country.getCountryById", countryId=country_id)
        return Country.model_validate(raw)

    async def get_all(self) -> dict[str, Country]:
        """
        Get all countries.
        Returns a dict keyed by country ID for O(1) lookups.
        """
        raw = await self._get_swr("country.getAllCountries", ttl_seconds=3600)
        if isinstance(raw, dict):
            return {k: Country.model_validate(v) for k, v in raw.items()}
        if isinstance(raw, list):
            countries = [Country.model_validate(c) for c in raw]
            return {c.id: c for c in countries if c.id}
        return {}

    async def find_by_name(self, name: str) -> Country | None:
        """
        Client-side helper: return the country matching `name` (case-insensitive).

        Returns None if no country with that name exists.
        """
        countries = await self.get_all()
        name_lower = name.lower()
        for country in countries.values():
            if country.name and country.name.lower() == name_lower:
                return country
        return None

    async def get_strategic_resource_bonuses(
        self, country_id: str
    ) -> StrategicResourceBonuses | None:
        """
        Get the strategic resource bonuses that apply to a country.

        An alliance member gets its alliance's bonuses; a country outside every alliance gets
        its own (without ``alliance_id``). Returns ``None`` when the country holds no strategic
        resource or the ID is unknown.
        """
        raw = await self._get("country.getStrategicResourceBonuses", countryId=country_id)
        if raw is None:
            return None
        return StrategicResourceBonuses.model_validate(raw)

    async def get_unrest_data(self, country_id: str) -> CountryUnrest:
        """Get a country's unrest bar, cap and revolution state."""
        raw = await self._get("country.getUnrestData", countryId=country_id)
        return CountryUnrest.model_validate(raw)
