"""Tests for integration setup and migration."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from custom_components.jourferier import async_migrate_entry
from custom_components.jourferier.const import (
    CONF_COUNTRY,
    CONF_LANGUAGE,
    DEFAULT_COUNTRY,
)


@pytest.mark.asyncio
async def test_migrate_entry_v1_to_v2() -> None:
    """Verify v1 entries are migrated to v2 with default FR country and language."""
    hass = MagicMock()
    entry = MagicMock()
    entry.entry_id = "entry_1"
    entry.version = 1
    entry.data = {}
    entry.options = {"alsace_moselle": True}

    result = await async_migrate_entry(hass, entry)

    assert result is True
    calls = hass.config_entries.async_update_entry.call_args_list
    assert calls[0].kwargs["version"] == 2
    kwargs = calls[0].kwargs
    assert calls[-1].kwargs["version"] == 3
    assert kwargs["options"][CONF_COUNTRY] == DEFAULT_COUNTRY
    assert kwargs["options"][CONF_LANGUAGE] == "fr"
    assert kwargs["options"]["alsace_moselle"] is True


@pytest.mark.asyncio
async def test_migrate_entry_future_version_fails() -> None:
    """Verify unknown future entry versions return False."""
    hass = MagicMock()
    entry = MagicMock()
    entry.version = 99

    assert await async_migrate_entry(hass, entry) is False
