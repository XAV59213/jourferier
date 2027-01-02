"""Binary sensors pour indiquer si aujourd'hui ou demain est un jour férié."""
from __future__ import annotations

from datetime import timedelta

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .anecdotes import anecdote_settings, get_anecdote
from .const import (
    ATTR_ANECDOTE,
    ATTR_ANECDOTE_EN,
    ATTR_DATE,
    ATTR_HOLIDAY_NAME,
    DOMAIN,
    get_device_info,
    get_holidays,
    holiday_calc_settings,
    holiday_settings_from_entry,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configurer la plateforme binary_sensor."""
    async_add_entities([EstFerieBinarySensor(entry), DemainFerieBinarySensor(entry)])


class _HolidayBinarySensor(BinarySensorEntity):
    """Base commune pour les binary sensors jours fériés."""

    _attr_has_entity_name = True
    _offset_days = 0

    def __init__(self, entry) -> None:
        self._entry = entry
        self._attr_device_info = get_device_info()
        self._attr_is_on = False
        self._attr_extra_state_attributes = {}

    def update(self) -> None:
        target = dt_util.now().date() + timedelta(days=self._offset_days)
        settings = holiday_settings_from_entry(self._entry)
        holidays = get_holidays(target.year, **holiday_calc_settings(settings))
        self._attr_is_on = target in holidays
        anecdote = (
            get_anecdote(target, holidays[target], **anecdote_settings(settings))
            if target in holidays
            else None
        )
        self._attr_extra_state_attributes = {
            ATTR_HOLIDAY_NAME: holidays.get(target, "Aucun"),
            ATTR_DATE: target.strftime("%d:%m"),
            ATTR_ANECDOTE: anecdote["fr"] if anecdote else None,
            ATTR_ANECDOTE_EN: anecdote["en"] if anecdote else None,
        }


class EstFerieBinarySensor(_HolidayBinarySensor):
    """True si aujourd'hui est férié."""

    _attr_name = "Est Férié"
    _attr_translation_key = "est_ferie"
    _attr_unique_id = f"{DOMAIN}_est_ferie"
    _attr_icon = "mdi:calendar-star"
    _offset_days = 0


class DemainFerieBinarySensor(_HolidayBinarySensor):
    """True si demain est férié."""

    _attr_name = "Demain est Férié"
    _attr_translation_key = "demain_est_ferie"
    _attr_unique_id = f"{DOMAIN}_demain_ferie"
    _attr_icon = "mdi:calendar-arrow-right"
    _offset_days = 1
