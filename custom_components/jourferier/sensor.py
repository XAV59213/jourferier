"""Capteur pour afficher si aujourd'hui est un jour férié."""
from __future__ import annotations

import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .anecdotes import anecdote_settings, get_anecdote
from .const import (
    ATTR_ANECDOTE,
    ATTR_ANECDOTE_EN,
    ATTR_DATE,
    ATTR_DAYS_UNTIL,
    ATTR_HOLIDAY_NAME,
    ATTR_NEXT_HOLIDAY,
    ATTR_NEXT_HOLIDAY_ANECDOTE,
    ATTR_NEXT_HOLIDAY_ANECDOTE_EN,
    ATTR_PROCHAIN_PONT_POTENTIEL,
    SENSOR_NAME,
    SENSOR_UNIQUE_ID,
    get_device_info,
    get_holidays,
    get_next_potential_bridge,
    holiday_settings_from_entry,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configurer la plateforme sensor."""
    async_add_entities([JourFerieSensor(entry)])


class JourFerieSensor(SensorEntity):
    """Capteur principal indiquant le jour férié du jour et le prochain."""

    def __init__(self, entry: ConfigEntry) -> None:
        self._entry = entry
        self._attr_name = SENSOR_NAME
        self._attr_unique_id = SENSOR_UNIQUE_ID
        self._attr_icon = "mdi:calendar-star"
        self._attr_native_value: str | None = None
        self._attr_extra_state_attributes: dict[str, object] = {}
        self._attr_device_info = get_device_info()

    def update(self) -> None:
        """Mettre à jour l'état et les attributs du capteur."""
        today = dt_util.now().date()
        settings = holiday_settings_from_entry(self._entry)
        holidays = get_holidays(today.year, **settings)
        today_holiday = holidays.get(today)
        self._attr_native_value = today_holiday if today_holiday else "aucun"

        # Inclure aussi l'année suivante pour calcul anticipé
        all_holidays = {**holidays, **get_holidays(today.year + 1, **settings)}
        next_holiday = None
        next_holiday_date = None
        days_until = None
        for holiday_date in sorted(all_holidays):
            if holiday_date > today:
                next_holiday = all_holidays[holiday_date]
                next_holiday_date = holiday_date
                days_until = (holiday_date - today).days
                break

        anecdote_kwargs = anecdote_settings(settings)
        today_anecdote = (
            get_anecdote(today, today_holiday, **anecdote_kwargs)
            if today_holiday
            else None
        )
        next_anecdote = (
            get_anecdote(next_holiday_date, next_holiday, **anecdote_kwargs)
            if next_holiday
            else None
        )

        next_potential_bridge = get_next_potential_bridge(today, **settings)

        self._attr_extra_state_attributes = {
            ATTR_HOLIDAY_NAME: self._attr_native_value,
            ATTR_DATE: today.strftime("%d:%m"),
            ATTR_NEXT_HOLIDAY: next_holiday,
            ATTR_DAYS_UNTIL: days_until,
            ATTR_PROCHAIN_PONT_POTENTIEL: (
                next_potential_bridge.strftime("%d:%m")
                if next_potential_bridge
                else "aucun"
            ),
            ATTR_ANECDOTE: today_anecdote["fr"] if today_anecdote else None,
            ATTR_ANECDOTE_EN: today_anecdote["en"] if today_anecdote else None,
            ATTR_NEXT_HOLIDAY_ANECDOTE: next_anecdote["fr"] if next_anecdote else None,
            ATTR_NEXT_HOLIDAY_ANECDOTE_EN: (
                next_anecdote["en"] if next_anecdote else None
            ),
        }
