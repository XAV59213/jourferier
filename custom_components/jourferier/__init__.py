"""Composant Jour Férié pour Home Assistant."""
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv

from .const import CONF_COUNTRY, CONF_LANGUAGE, DEFAULT_COUNTRY, DOMAIN

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor", "calendar", "binary_sensor"]

# Définir un schéma vide pour indiquer que l'intégration est gérée via config_flow
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Configurer le composant."""
    _LOGGER.info("Initialisation de %s", DOMAIN)
    return True

async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrer une entrée existante sans casser le comportement actuel.

    Version 1 → 2 : le pays absent devient la France, l'option Alsace-Moselle
    déjà enregistrée est conservée, la langue des libellés FR est figée à
    « fr » pour garder les noms historiques.
    Version 2 → 3 : ajout du pays natal facultatif ; absent = aucun.
    """
    if entry.version > 3:
        _LOGGER.error("Version d'entrée inconnue : %s", entry.version)
        return False

    version = entry.version
    if version < 2:
        options = dict(entry.options)
        data = dict(entry.data)
        if CONF_COUNTRY not in options:
            options[CONF_COUNTRY] = data.get(CONF_COUNTRY, DEFAULT_COUNTRY)
        if options.get(CONF_COUNTRY) == DEFAULT_COUNTRY and CONF_LANGUAGE not in options:
            options[CONF_LANGUAGE] = "fr"
        hass.config_entries.async_update_entry(entry, data=data, options=options, version=2)
        version = 2
        _LOGGER.info("Entrée %s migrée vers la version 2 (pays=%s)", entry.entry_id, options[CONF_COUNTRY])

    if version < 3:
        # Version 2 → 3 : le pays natal est facultatif. Une entrée existante
        # n'en a pas, ce qui équivaut à « aucun » : rien n'est ajouté.
        hass.config_entries.async_update_entry(entry, version=3)
        _LOGGER.info("Entrée %s migrée vers la version 3 (pays natal : aucun)", entry.entry_id)

    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Configurer une entrée de configuration."""
    _LOGGER.info("Configuration de l'entrée pour %s", DOMAIN)
    domain_data = hass.data.setdefault(DOMAIN, {})
    if not domain_data.get("frontend_registered"):
        from .frontend import JSModuleRegistration

        try:
            await JSModuleRegistration(hass).async_register()
            domain_data["frontend_registered"] = True
        except Exception:
            _LOGGER.exception("Échec d'enregistrement de la carte Lovelace")
    try:
        _LOGGER.debug("Chargement des plateformes : %s", ", ".join(PLATFORMS))
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
        _LOGGER.info("Plateformes %s configurées avec succès", ", ".join(PLATFORMS))
    except Exception as e:
        _LOGGER.error("Erreur lors de la configuration des plateformes : %s", e)
        raise ConfigEntryNotReady from e

    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True

async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Recharger l'entrée lorsque les options changent."""
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Décharger une entrée de configuration."""
    _LOGGER.info("Déchargement des plateformes pour %s", DOMAIN)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
