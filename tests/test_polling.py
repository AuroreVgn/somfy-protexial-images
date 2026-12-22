"""Tests for the armed/idle polling controller in the image integration."""

from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.somfy_protexial.polling import PollingController, is_armed


def _store(data=None):
    store = MagicMock()
    store.async_load = AsyncMock(return_value=data)
    store.async_save = AsyncMock()
    return store


def test_is_armed_checks_all_zones():
    assert is_armed({"zoneA": "on"})
    assert is_armed({"zoneC": "on"})
    assert not is_armed({"zoneA": "off", "zoneB": "off", "zoneC": "off"})
    assert not is_armed(None)


@pytest.mark.asyncio
async def test_active_and_idle_intervals_switch_with_alarm_state():
    polling = PollingController(
        _store(), {"scan_interval": 60, "idle_scan_interval": 1800}
    )
    await polling.async_load()
    assert polling.current_interval() == timedelta(seconds=60)
    polling.update_armed({"zoneA": "off", "zoneB": "off", "zoneC": "off"})
    assert polling.current_interval() == timedelta(seconds=1800)
    polling.update_armed({"zoneB": "on"})
    assert polling.current_interval() == timedelta(seconds=60)


@pytest.mark.asyncio
async def test_zero_interval_disables_polling():
    polling = PollingController(
        _store(), {"scan_interval": 60, "idle_scan_interval": 0}
    )
    polling.update_armed({})
    assert polling.current_interval() is None


@pytest.mark.asyncio
async def test_async_set_persists_both_intervals():
    store = _store()
    polling = PollingController(store, {"scan_interval": 60, "idle_scan_interval": 900})
    await polling.async_set("idle", 1200)
    store.async_save.assert_awaited_once_with({"value": 60, "idle": 1200})
    assert polling.get("idle") == 1200
