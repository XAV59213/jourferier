"""Tests for EstFerieBinarySensor and DemainFerieBinarySensor."""
from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock, patch

from custom_components.jourferier.binary_sensor import (
    DemainFerieBinarySensor,
    EstFerieBinarySensor,
)
from custom_components.jourferier.const import ATTR_DATE, ATTR_HOLIDAY_NAME


def test_binary_sensors_on_new_years_eve(mock_config_entry: MagicMock) -> None:
    """On Dec 31, today is not a holiday and tomorrow is Jour de l'An."""
    today_sensor = EstFerieBinarySensor(mock_config_entry)
    tomorrow_sensor = DemainFerieBinarySensor(mock_config_entry)
    fake_now = datetime(2026, 12, 31, 12, 0)

    with patch(
        "custom_components.jourferier.binary_sensor.dt_util.now",
        return_value=fake_now,
    ):
        today_sensor.update()
        tomorrow_sensor.update()

    assert today_sensor.is_on is False
    assert today_sensor.extra_state_attributes[ATTR_HOLIDAY_NAME] == "Aucun"
    assert today_sensor.extra_state_attributes[ATTR_DATE] == "31:12"

    assert tomorrow_sensor.is_on is True
    assert tomorrow_sensor.extra_state_attributes[ATTR_HOLIDAY_NAME] == "Jour de l’An"
    assert tomorrow_sensor.extra_state_attributes[ATTR_DATE] == "01:01"
