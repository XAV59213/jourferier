"""Tests for JourFerieCalendar."""
from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from custom_components.jourferier.calendar import JourFerieCalendar


def test_calendar_next_event(mock_config_entry: MagicMock) -> None:
    """Verify calendar.event returns current or next holiday."""
    calendar = JourFerieCalendar(mock_config_entry)
    fake_now = datetime(2027, 1, 1, 10, 0, tzinfo=calendar._generate_events_for_years(2027, 2027)[0].start.tzinfo)

    with patch("custom_components.jourferier.calendar.dt_util.now", return_value=fake_now):
        ev = calendar.event

    assert ev is not None
    assert ev.summary == "Jour de l’An"


@pytest.mark.asyncio
async def test_calendar_async_get_events(mock_config_entry: MagicMock) -> None:
    """Verify async_get_events filters events within the requested range."""
    calendar = JourFerieCalendar(mock_config_entry)
    events = await calendar.async_get_events(
        MagicMock(),
        datetime(2027, 5, 1, 0, 0),
        datetime(2027, 5, 31, 23, 59),
    )
    summaries = [event.summary for event in events]
    assert summaries == ["Fête du Travail", "Victoire 1945"]
