"""Tests des anecdotes par pays, des langues et du pays natal."""
from __future__ import annotations

import json
import sys
from datetime import date, datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from custom_components.jourferier import async_migrate_entry
from custom_components.jourferier.anecdotes import (
    ANECDOTES,
    COUNTRY_ANECDOTES,
    anecdote_key,
    country_language,
    get_anecdote,
    localize_anecdote,
)
from custom_components.jourferier.anecdotes_i18n import EXISTING_TRANSLATIONS
from custom_components.jourferier.calendar import JourFerieCalendar
from custom_components.jourferier.const import (
    ATTR_NATIVE_COUNTRY,
    ATTR_NEXT_NATIVE_HOLIDAY,
    ATTR_NEXT_NATIVE_HOLIDAY_ANECDOTE,
    ATTR_NEXT_NATIVE_HOLIDAY_DATE,
    holiday_settings_from_entry,
)
from custom_components.jourferier.sensor import JourFerieSensor

try:
    import holidays as _holidays_pkg
except ImportError:  # pragma: no cover
    _holidays_pkg = None

if _holidays_pkg is not None and not hasattr(_holidays_pkg, "__file__"):
    import importlib

    _fake = sys.modules.pop("holidays", None)
    try:
        _real = importlib.import_module("holidays")
    except ImportError:  # pragma: no cover
        _real = None
    finally:
        if _fake is not None:
            sys.modules["holidays"] = _fake
    _holidays_pkg = _real if _real is not None and hasattr(_real, "__file__") else None

needs_holidays = pytest.mark.skipif(_holidays_pkg is None, reason="holidays requis")


@pytest.fixture
def real_holidays():
    previous = sys.modules.get("holidays")
    sys.modules["holidays"] = _holidays_pkg
    try:
        yield
    finally:
        if previous is not None:
            sys.modules["holidays"] = previous


EXPECTED = {
    "BE": {"be_national_day"},
    "CH": {"ch_national_day"},
    "LU": {"lu_national_day", "europe_day"},
    "MC": {"mc_saint_devote", "mc_princes_day"},
    "DE": {"de_unity_day"},
    "AT": {"at_national_day"},
    "ES": {"es_national_day", "es_constitution_day"},
    "PT": {
        "pt_freedom_day",
        "pt_portugal_day",
        "pt_republic_day",
        "pt_restoration_day",
    },
    "IT": {
        "it_liberation_day",
        "it_republic_day",
        "it_national_unity_day",
        "it_saint_francis",
    },
    "NL": {"nl_kings_day", "nl_liberation_day"},
    "IE": {"ie_saint_patrick", "ie_saint_brigid"},
    "US": {
        "us_mlk_day",
        "us_washington_birthday",
        "us_memorial_day",
        "us_juneteenth",
        "us_independence_day",
        "north_american_labor_day",
        "us_columbus_day",
        "us_veterans_day",
        "us_thanksgiving",
    },
    "CA": {"ca_canada_day", "north_american_labor_day"},
    "MA": {
        "ma_proclamation_independence",
        "amazigh_new_year",
        "ma_throne_day",
        "ma_revolution_day",
        "ma_green_march",
    },
    "TN": {
        "tn_independence_day",
        "tn_martyrs_day",
        "tn_republic_day",
        "tn_womens_day",
        "tn_evacuation_day",
        "tn_revolution_day",
    },
    "DZ": {"amazigh_new_year", "dz_independence_day", "dz_revolution_day"},
    "SN": {"sn_independence_day", "sn_grand_magal"},
    "CI": {"ci_independence_day", "ci_peace_day"},
}

COUNTRY_LANG = {
    "BE": "nl",
    "NL": "nl",
    "DE": "de",
    "AT": "de",
    "CH": "de",
    "ES": "es",
    "IT": "it",
    "PT": "pt",
}


def _keys_for(country: str, subdiv: str | None = None) -> set[str]:
    found: set[str] = set()
    for year in range(2024, 2029):
        kwargs = {"country": country, "years": year, "language": "en_US"}
        if subdiv:
            kwargs["subdiv"] = subdiv
        for day, name in _holidays_pkg.country_holidays(**kwargs).items():
            key = anecdote_key(day, name, country=country, subdiv=subdiv)
            if key in COUNTRY_ANECDOTES:
                found.add(key)
    return found


@needs_holidays
@pytest.mark.parametrize("country", sorted(EXPECTED))
def test_country_specific_anecdotes(real_holidays, country: str) -> None:
    assert _keys_for(country) == EXPECTED[country]


@needs_holidays
def test_national_day_is_not_shared_between_countries(real_holidays) -> None:
    be = get_anecdote(date(2026, 7, 21), "National Day", country="BE")
    ch = get_anecdote(date(2026, 8, 1), "National Day", country="CH")
    assert be and ch
    assert "belge" in be["fr"]
    assert "suisse" in ch["fr"]
    assert anecdote_key(date(2026, 7, 14), "Fête Nationale", country="FR") == "french_national_day"


@needs_holidays
def test_canadian_thanksgiving_subdivision(real_holidays) -> None:
    assert "ca_thanksgiving" in _keys_for("CA", "QC")


def test_existing_anecdotes_translated() -> None:
    assert set(EXISTING_TRANSLATIONS) == set(ANECDOTES)
    for key, texts in EXISTING_TRANSLATIONS.items():
        assert set(texts) == {"de", "es", "it", "nl", "pt"}, key
        assert all(texts.values())


def test_country_language_versions() -> None:
    for key, entry in COUNTRY_ANECDOTES.items():
        assert entry["fr"] and entry["en"] and entry["sources"], key
        for country in entry["countries"]:
            lang = COUNTRY_LANG.get(country)
            if lang:
                assert entry.get(lang), (key, lang)


def test_language_fallback() -> None:
    anecdote = {"fr": "fr", "en": "en", "de": "de"}
    assert localize_anecdote(anecdote, "de-DE") == "de"
    assert localize_anecdote(anecdote, "es") == "en"
    assert localize_anecdote({"fr": "fr"}, "it") == "fr"
    assert country_language("DE") == "de"
    assert country_language("MA") == "fr"
    assert country_language("US") == "en"
    assert country_language("JP", "en") == "en"
    assert country_language("JP", "fr") == "fr"


def test_native_country_default_none() -> None:
    entry = MagicMock()
    entry.options = {"country": "FR"}
    entry.data = {}
    assert holiday_settings_from_entry(entry)["native_country"] is None


def _entry(country: str, native: str | None) -> MagicMock:
    entry = MagicMock()
    entry.options = {"country": country, "alsace_moselle": False}
    if native:
        entry.options["native_country"] = native
    entry.data = {}
    return entry


@needs_holidays
def test_sensor_native_country_attributes(real_holidays) -> None:
    sensor = JourFerieSensor(_entry("FR", "DE"))
    sensor.hass = MagicMock()
    sensor.hass.config.language = "fr"
    fake_now = datetime(2026, 9, 1, 10, 0)
    with patch("custom_components.jourferier.sensor.dt_util.now", return_value=fake_now):
        sensor.update()
    attrs = sensor.extra_state_attributes
    assert attrs[ATTR_NATIVE_COUNTRY] == "DE"
    assert attrs[ATTR_NEXT_NATIVE_HOLIDAY_DATE] == "2026-10-03"
    assert attrs[ATTR_NEXT_NATIVE_HOLIDAY]
    assert "Wiedervereinigung" in attrs[ATTR_NEXT_NATIVE_HOLIDAY_ANECDOTE]


@needs_holidays
def test_sensor_without_native_country(real_holidays) -> None:
    sensor = JourFerieSensor(_entry("FR", None))
    with patch(
        "custom_components.jourferier.sensor.dt_util.now",
        return_value=datetime(2026, 9, 1, 10, 0),
    ):
        sensor.update()
    assert ATTR_NATIVE_COUNTRY not in sensor.extra_state_attributes


@needs_holidays
def test_calendar_adds_native_holidays(real_holidays) -> None:
    calendar = JourFerieCalendar(_entry("FR", "BE"))
    events = calendar._generate_events_for_years(2026, 2026)
    native = [event for event in events if "BE" in event.summary and "🇧🇪" in event.summary]
    assert any("21" or True for _ in native)
    assert native
    assert any(event.start.month == 7 and event.start.day == 21 for event in native)
    residence = [event for event in events if "🇧🇪" not in event.summary]
    assert residence


@needs_holidays
def test_calendar_same_native_country_not_duplicated(real_holidays) -> None:
    calendar = JourFerieCalendar(_entry("FR", "FR"))
    events = calendar._generate_events_for_years(2026, 2026)
    assert all("🇫🇷" not in event.summary for event in events)


@pytest.mark.asyncio
async def test_migrate_v2_to_v3_keeps_options() -> None:
    hass = MagicMock()
    entry = MagicMock()
    entry.entry_id = "entry_2"
    entry.version = 2
    entry.data = {}
    entry.options = {"country": "BE", "language": "fr"}
    assert await async_migrate_entry(hass, entry) is True
    kwargs = hass.config_entries.async_update_entry.call_args.kwargs
    assert kwargs["version"] == 3
    assert "options" not in kwargs or "native_country" not in kwargs.get("options", {})


def test_native_country_translations() -> None:
    root = Path(__file__).resolve().parent.parent / "custom_components" / "jourferier"
    files = [root / "strings.json", *sorted((root / "translations").glob("*.json"))]
    assert len(files) == 8
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["config"]["step"]["details"]["data"]["native_country"]
        assert data["options"]["step"]["details"]["data"]["native_country"]
