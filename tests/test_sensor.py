"""Tests for JourFerieSensor."""
from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock, patch

from custom_components.jourferier.const import (
    ATTR_DATE,
    ATTR_DAYS_UNTIL,
    ATTR_HOLIDAY_NAME,
    ATTR_NEXT_HOLIDAY,
    ATTR_PROCHAIN_PONT_POTENTIEL,
)
from custom_components.jourferier.sensor import JourFerieSensor


def test_sensor_on_holiday(mock_config_entry: MagicMock) -> None:
    """Verify native_value, state, and attributes on a public holiday."""
    sensor = JourFerieSensor(mock_config_entry)
    fake_now = datetime(2027, 1, 1, 10, 0)

    with patch("custom_components.jourferier.sensor.dt_util.now", return_value=fake_now):
        sensor.update()

    assert sensor.native_value == "Jour de l’An"
    assert sensor.state == "Jour de l’An"
    attrs = sensor.extra_state_attributes
    assert attrs[ATTR_HOLIDAY_NAME] == "Jour de l’An"
    assert attrs[ATTR_DATE] == "01:01"
    assert attrs[ATTR_NEXT_HOLIDAY] == "Fête du Travail"
    assert attrs[ATTR_DAYS_UNTIL] == 120
    assert ATTR_PROCHAIN_PONT_POTENTIEL in attrs


def test_sensor_on_regular_day(mock_config_entry: MagicMock) -> None:
    """Verify native_value is 'aucun' on a non-holiday."""
    sensor = JourFerieSensor(mock_config_entry)
    fake_now = datetime(2027, 1, 2, 10, 0)

    with patch("custom_components.jourferier.sensor.dt_util.now", return_value=fake_now):
        sensor.update()

    assert sensor.native_value == "aucun"
    assert sensor.state == "aucun"
    assert sensor.extra_state_attributes[ATTR_NEXT_HOLIDAY] == "Fête du Travail"
