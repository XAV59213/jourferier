"""Shared fixtures for jourferier tests."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Any, ClassVar
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Allow running tests even when the optional `holidays` package is not installed
# in the test environment.
if "holidays" not in sys.modules:
    fake_holidays = ModuleType("holidays")

    class _FakeCountryHolidays(dict):
        supported_languages = ("fr", "en_US")
        default_language = "fr"
        subdivisions_aliases: ClassVar[dict[str, str]] = {"Alsace": "6AE", "Moselle": "57"}

        @staticmethod
        def get_subdivision_aliases() -> dict[str, str]:
            return {"6AE": "Alsace", "57": "Moselle"}

    def _country_holidays(country: str = "FR", years: int | None = None, **_kwargs: Any) -> _FakeCountryHolidays:
        year = years or 2027
        data = {
            date(year, 1, 1): "Jour de l'an",
            date(year, 5, 1): "Fête du Travail",
            date(year, 5, 8): "Fête de la Victoire",
            date(year, 7, 14): "Fête nationale",
            date(year, 11, 11): "Armistice",
            date(year, 12, 25): "Noël",
        }
        if _kwargs.get("subdiv") in {"6AE", "57", "GES", "Alsace-Moselle"}:
            data[date(year, 12, 26)] = "Saint-Étienne"
        obj = _FakeCountryHolidays(data)
        return obj

    fake_holidays.list_supported_countries = lambda include_aliases=False: {
        "FR": ["6AE", "57"],
        "US": ["CA", "NY"],
    }
    fake_holidays.country_holidays = _country_holidays
    sys.modules["holidays"] = fake_holidays


@pytest.fixture
def mock_config_entry() -> MagicMock:
    """Return a minimal ConfigEntry mock for France."""
    entry = MagicMock()
    entry.entry_id = "test_entry_id"
    entry.version = 2
    entry.data = {}
    entry.options = {
        "country": "FR",
        "language": "fr",
        "alsace_moselle": False,
    }
    return entry
