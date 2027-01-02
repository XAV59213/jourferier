"""Tests des anecdotes des jours fériés."""
from __future__ import annotations

import sys
from datetime import date, datetime
from unittest.mock import MagicMock, patch

import pytest

from custom_components.jourferier.anecdotes import (
    ANECDOTES,
    anecdote_key,
    easter_sunday,
    get_anecdote,
)
from custom_components.jourferier.binary_sensor import (
    DemainFerieBinarySensor,
    EstFerieBinarySensor,
)
from custom_components.jourferier.calendar import JourFerieCalendar
from custom_components.jourferier.const import (
    ATTR_ANECDOTE,
    ATTR_ANECDOTE_EN,
    ATTR_NEXT_HOLIDAY_ANECDOTE,
    ATTR_NEXT_HOLIDAY_ANECDOTE_EN,
    HOLIDAY_DESCRIPTIONS,
    get_holidays,
)
from custom_components.jourferier.sensor import JourFerieSensor

try:
    import holidays as _holidays_pkg
except ImportError:  # pragma: no cover
    _holidays_pkg = None

# tests/conftest.py remplace holidays par un faux module quand il n'est pas
# encore importé : on recharge alors la vraie bibliothèque si elle est installée.
if _holidays_pkg is not None and not hasattr(_holidays_pkg, "__file__"):
    import importlib

    _fake = sys.modules.pop("holidays", None)
    try:
        _real = importlib.import_module("holidays")
    except ImportError:  # pragma: no cover
        _real = None
    finally:
        # Remettre le faux module utilisé par les autres tests.
        if _fake is not None:
            sys.modules["holidays"] = _fake
    _holidays_pkg = _real if _real is not None and hasattr(_real, "__file__") else None

REAL_HOLIDAYS = _holidays_pkg is not None


@pytest.fixture
def real_holidays():
    """Utiliser la vraie bibliothèque holidays pendant le test."""
    previous = sys.modules.get("holidays")
    sys.modules["holidays"] = _holidays_pkg
    try:
        yield
    finally:
        if previous is not None:
            sys.modules["holidays"] = previous


needs_holidays = pytest.mark.skipif(
    not REAL_HOLIDAYS, reason="bibliothèque holidays réelle requise"
)


def test_easter_dates() -> None:
    """Le calcul de Pâques correspond aux dates connues."""
    assert easter_sunday(2024) == date(2024, 3, 31)
    assert easter_sunday(2026) == date(2026, 4, 5)
    assert easter_sunday(2027) == date(2027, 3, 28)
    assert easter_sunday(2028) == date(2028, 4, 16)


def test_every_anecdote_has_fr_en_and_sources() -> None:
    """Chaque anecdote est rédigée en français et en anglais, avec ses sources."""
    assert len(ANECDOTES) >= 13
    for key, entry in ANECDOTES.items():
        assert entry["fr"].strip(), key
        assert entry["en"].strip(), key
        assert entry["sources"], key
        assert all(src.startswith("https://") for src in entry["sources"]), key


FRENCH_2027 = {
    date(2027, 1, 1): "new_year",
    date(2027, 3, 26): "good_friday",
    date(2027, 3, 29): "easter_monday",
    date(2027, 5, 1): "labour_day",
    date(2027, 5, 6): "ascension",
    date(2027, 5, 8): "victory_1945",
    date(2027, 5, 17): "pentecost_monday",
    date(2027, 7, 14): "french_national_day",
    date(2027, 8, 15): "assumption",
    date(2027, 11, 1): "all_saints",
    date(2027, 11, 11): "armistice_1918",
    date(2027, 12, 25): "christmas",
    date(2027, 12, 26): "saint_stephen",
}


@needs_holidays
@pytest.mark.parametrize("language", ["fr", "en_US", "th", "uk"])
def test_french_holidays_all_have_anecdote(language: str, real_holidays) -> None:
    """Les 11 fériés français et les 2 d'Alsace-Moselle ont une anecdote, quelle que soit la langue."""
    holidays = get_holidays(2027, True, country="FR", language=language)
    assert set(FRENCH_2027) <= set(holidays)
    for day, expected in FRENCH_2027.items():
        key = anecdote_key(
            day, holidays[day], country="FR", alsace_moselle=True
        )
        assert key == expected, (language, day, holidays[day])
        anecdote = get_anecdote(day, holidays[day], country="FR", alsace_moselle=True)
        assert anecdote and anecdote["fr"] and anecdote["en"]


@needs_holidays
def test_french_overseas_local_holiday_has_no_anecdote(real_holidays) -> None:
    """Un férié local d'outre-mer sans anecdote ne casse rien."""
    holidays = get_holidays(2027, country="FR", subdiv="971")
    local = [
        (day, name)
        for day, name in holidays.items()
        if "abolition" in name.casefold()
    ]
    assert local
    for day, name in local:
        assert get_anecdote(day, name, country="FR", subdiv="971") is None


@needs_holidays
def test_common_holidays_in_other_countries(real_holidays) -> None:
    """Les fériés communs sont reconnus dans d'autres pays et langues."""
    cases = [
        ("DE", None, "de", date(2026, 12, 25), "christmas"),
        ("DE", None, "de", date(2026, 4, 3), "good_friday"),
        ("BE", None, "fr", date(2026, 11, 11), "armistice_1918"),
        ("GB", None, None, date(2026, 12, 26), "boxing_day"),
        ("IT", None, "it", date(2026, 12, 26), "saint_stephen"),
        ("ES", None, "es", date(2026, 1, 6), "epiphany"),
        ("US", None, None, date(2026, 1, 1), "new_year"),
    ]
    for country, subdiv, language, day, expected in cases:
        holidays = get_holidays(day.year, country=country, subdiv=subdiv, language=language)
        assert day in holidays, (country, day)
        assert anecdote_key(
            day, holidays[day], country=country, subdiv=subdiv
        ) == expected, (country, holidays[day])


@needs_holidays
def test_french_only_and_ambiguous_holidays(real_holidays) -> None:
    """Pas d'anecdote française pour un autre pays, ni pour le Labor Day de septembre."""
    be = get_holidays(2026, country="BE", language="fr")
    assert anecdote_key(date(2026, 7, 21), be[date(2026, 7, 21)], country="BE") == "be_national_day"
    us = get_holidays(2026, country="US")
    labor = date(2026, 9, 7)
    assert labor in us
    assert anecdote_key(labor, us[labor], country="US") == "north_american_labor_day"


def test_unknown_holiday_returns_none() -> None:
    """Un férié inconnu, un nom vide ou une date absente donnent None."""
    assert get_anecdote(date(2027, 3, 4), "Fête inventée", country="FR") is None
    assert get_anecdote(date(2027, 6, 1), "Something else", country="XX") is None
    assert get_anecdote(None, "Noël") is None
    assert get_anecdote(date(2027, 12, 25), None) is None
    assert get_anecdote(date(2027, 12, 25), "") is None


def test_sensor_attributes_on_holiday(mock_config_entry: MagicMock) -> None:
    """Le capteur expose l'anecdote du jour et celle du prochain férié."""
    sensor = JourFerieSensor(mock_config_entry)
    with patch(
        "custom_components.jourferier.sensor.dt_util.now",
        return_value=datetime(2027, 1, 1, 10, 0),
    ):
        sensor.update()
    attrs = sensor.extra_state_attributes
    assert attrs[ATTR_ANECDOTE] == ANECDOTES["new_year"]["fr"]
    assert attrs[ATTR_ANECDOTE_EN] == ANECDOTES["new_year"]["en"]
    assert attrs[ATTR_NEXT_HOLIDAY_ANECDOTE] == ANECDOTES["labour_day"]["fr"]
    assert attrs[ATTR_NEXT_HOLIDAY_ANECDOTE_EN] == ANECDOTES["labour_day"]["en"]


def test_sensor_attributes_on_regular_day(mock_config_entry: MagicMock) -> None:
    """Hors jour férié, l'anecdote du jour est vide, celle du prochain reste présente."""
    sensor = JourFerieSensor(mock_config_entry)
    with patch(
        "custom_components.jourferier.sensor.dt_util.now",
        return_value=datetime(2027, 1, 2, 10, 0),
    ):
        sensor.update()
    attrs = sensor.extra_state_attributes
    assert attrs[ATTR_ANECDOTE] is None
    assert attrs[ATTR_ANECDOTE_EN] is None
    assert attrs[ATTR_NEXT_HOLIDAY_ANECDOTE] == ANECDOTES["labour_day"]["fr"]


def test_binary_sensors_expose_anecdote(mock_config_entry: MagicMock) -> None:
    """Les binary sensors exposent l'anecdote du jour concerné."""
    today = EstFerieBinarySensor(mock_config_entry)
    tomorrow = DemainFerieBinarySensor(mock_config_entry)
    with patch(
        "custom_components.jourferier.binary_sensor.dt_util.now",
        return_value=datetime(2026, 12, 31, 10, 0),
    ):
        today.update()
        tomorrow.update()
    assert today.extra_state_attributes[ATTR_ANECDOTE] is None
    assert (
        tomorrow.extra_state_attributes[ATTR_ANECDOTE]
        == ANECDOTES["new_year"]["fr"]
    )
    assert (
        tomorrow.extra_state_attributes[ATTR_ANECDOTE_EN]
        == ANECDOTES["new_year"]["en"]
    )


@pytest.mark.asyncio
async def test_calendar_description_contains_anecdote(
    mock_config_entry: MagicMock,
) -> None:
    """La description d'un événement du calendrier contient l'anecdote."""
    calendar = JourFerieCalendar(mock_config_entry)
    events = await calendar.async_get_events(
        MagicMock(), datetime(2027, 1, 1), datetime(2027, 1, 1, 23, 59)
    )
    assert len(events) == 1
    description = events[0].description or ""
    assert description.startswith(HOLIDAY_DESCRIPTIONS["Jour de l’An"])
    assert ANECDOTES["new_year"]["fr"] in description
