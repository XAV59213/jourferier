"""Capteur de calendrier pour les jours fériés."""
from __future__ import annotations

import logging
from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .anecdotes import (
    anecdote_settings,
    country_flag,
    country_language,
    get_anecdote,
    localize_anecdote,
)
from .const import (
    HOLIDAY_DESCRIPTIONS,
    get_device_info,
    get_holidays,
    holiday_calc_settings,
    holiday_settings_from_entry,
)

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configurer l'entité calendrier à partir d'une entrée de configuration."""
    _LOGGER.info("Configuration de la plateforme calendrier pour %s", config_entry.entry_id)
    try:
        async_add_entities([JourFerieCalendar(config_entry)], update_before_add=False)
        _LOGGER.info("Entité calendrier ajoutée avec succès")
    except Exception:
        _LOGGER.exception("Erreur lors de la configuration de la plateforme calendrier")
        raise

class JourFerieCalendar(CalendarEntity):
    """Entité calendrier pour les jours fériés."""

    def __init__(self, config_entry: ConfigEntry):
        """Initialiser le calendrier des jours fériés."""
        _LOGGER.debug("Initialisation de JourFerieCalendar")
        self._config_entry = config_entry
        self._attr_name = "Calendrier des Jours Fériés"
        self._attr_unique_id = "calendrier_des_jours_feries"
        self._attr_device_info = get_device_info()

    def _generate_events_for_years(self, start_year: int, end_year: int) -> list[CalendarEvent]:
        """Générer les événements pour une plage d'années."""
        events = []
        settings = holiday_settings_from_entry(self._config_entry)
        anecdote_kwargs = anecdote_settings(settings)
        for year in range(start_year, end_year + 1):
            holidays = get_holidays(year, **holiday_calc_settings(settings))
            for holiday_date, name in holidays.items():
                try:
                    event_date = datetime.combine(
                        holiday_date,
                        datetime.min.time(),
                        tzinfo=dt_util.get_default_time_zone(),
                    )
                    description = HOLIDAY_DESCRIPTIONS.get(name, "")
                    anecdote = get_anecdote(holiday_date, name, **anecdote_kwargs)
                    if anecdote:
                        description = (
                            f"{description}\n\n{anecdote['fr']}"
                            if description
                            else anecdote["fr"]
                        )
                    events.append(
                        CalendarEvent(
                            summary=name,
                            description=description,
                            start=event_date.replace(hour=0, minute=0),
                            end=event_date.replace(hour=23, minute=59),
                        )
                    )
                except Exception as e:  # noqa: BLE001
                    _LOGGER.error("Erreur lors de la création de l'événement %s : %s", name, e)
            native_country = settings.get("native_country")
            if native_country and native_country != settings.get("country"):
                native_settings = {
                    "country": native_country,
                    "subdiv": None,
                    "language": None,
                    "alsace_moselle": False,
                }
                flag = country_flag(native_country)
                prefix = f"{flag} {native_country}".strip()
                hass_language = getattr(
                    getattr(getattr(self, "hass", None), "config", None),
                    "language",
                    None,
                )
                native_lang = country_language(native_country, hass_language)
                for holiday_date, name in get_holidays(year, **native_settings).items():
                    try:
                        event_date = datetime.combine(
                            holiday_date,
                            datetime.min.time(),
                            tzinfo=dt_util.get_default_time_zone(),
                        )
                        anecdote = get_anecdote(
                            holiday_date, name, **anecdote_settings(native_settings)
                        )
                        description = localize_anecdote(anecdote, native_lang) or ""
                        events.append(
                            CalendarEvent(
                                summary=f"{prefix} · {name}",
                                description=description,
                                start=event_date.replace(hour=0, minute=0),
                                end=event_date.replace(hour=23, minute=59),
                            )
                        )
                    except Exception as e:  # noqa: BLE001
                        _LOGGER.error(
                            "Erreur lors de la création de l'événement natal %s : %s",
                            name,
                            e,
                        )
        return sorted(events, key=lambda x: x.start)

    @property
    def event(self) -> CalendarEvent | None:
        """Retourner l'événement en cours ou le prochain événement."""
        now = dt_util.now()
        current_year = now.year
        # Génère pour l'année courante et la suivante pour avoir le prochain
        events = self._generate_events_for_years(current_year, current_year + 1)
        for ev in events:
            if ev.start <= now < ev.end:
                return ev
            if ev.start > now:
                return ev
        return None

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        """Retourner les événements entre deux dates."""
        start = start_date.date()
        end = end_date.date()

        events = self._generate_events_for_years(start.year, end.year)
        return [
            event
            for event in events
            if start
            <= (event.start.date() if isinstance(event.start, datetime) else event.start)
            <= end
        ]
