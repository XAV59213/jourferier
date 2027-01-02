"""Capteur pour afficher si aujourd'hui est un jour férié."""
from __future__ import annotations

import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .anecdotes import (
    anecdote_settings,
    country_language,
    get_anecdote,
    localize_anecdote,
)
from .const import (
    ATTR_ANECDOTE,
    ATTR_ANECDOTE_EN,
    ATTR_ANECDOTE_TRANSLATIONS,
    ATTR_NATIVE_COUNTRY,
    ATTR_NEXT_NATIVE_HOLIDAY,
    ATTR_NEXT_NATIVE_HOLIDAY_ANECDOTE,
    ATTR_NEXT_NATIVE_HOLIDAY_DATE,
    ATTR_NEXT_HOLIDAY_ANECDOTE_TRANSLATIONS,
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
    holiday_calc_settings,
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
        holidays = get_holidays(today.year, **holiday_calc_settings(settings))
        today_holiday = holidays.get(today)
        self._attr_native_value = today_holiday if today_holiday else "aucun"

        # Inclure aussi l'année suivante pour calcul anticipé
        all_holidays = {**holidays, **get_holidays(today.year + 1, **holiday_calc_settings(settings))}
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

        next_potential_bridge = get_next_potential_bridge(today, **holiday_calc_settings(settings))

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
            ATTR_ANECDOTE_TRANSLATIONS: today_anecdote,
            ATTR_NEXT_HOLIDAY_ANECDOTE_TRANSLATIONS: next_anecdote,
        }

        native_country = settings.get("native_country")
        if native_country:
            native_settings = {
                "country": native_country,
                "subdiv": None,
                "language": None,
                "alsace_moselle": False,
            }
            native_holidays = {
                **get_holidays(today.year, **native_settings),
                **get_holidays(today.year + 1, **native_settings),
            }
            next_native = None
            next_native_date = None
            for holiday_date in sorted(native_holidays):
                if holiday_date > today:
                    next_native = native_holidays[holiday_date]
                    next_native_date = holiday_date
                    break
            native_anecdote = (
                get_anecdote(
                    next_native_date,
                    next_native,
                    **anecdote_settings(native_settings),
                )
                if next_native
                else None
            )
            hass_language = getattr(getattr(self, "hass", None), "config", None)
            hass_language = getattr(hass_language, "language", None)
            native_lang = country_language(native_country, hass_language)
            self._attr_extra_state_attributes.update(
                {
                    ATTR_NATIVE_COUNTRY: native_country,
                    ATTR_NEXT_NATIVE_HOLIDAY: next_native,
                    ATTR_NEXT_NATIVE_HOLIDAY_DATE: (
                        next_native_date.isoformat() if next_native_date else None
                    ),
                    ATTR_NEXT_NATIVE_HOLIDAY_ANECDOTE: localize_anecdote(
                        native_anecdote, native_lang
                    ),
                }
            )
