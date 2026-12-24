"""Tests for Smart Heating coordinator diagnostics."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.smart_heating.const import (
    CONF_OUTDOOR_SENSOR,
    CONF_ROOMS,
    DOMAIN,
)
from custom_components.smart_heating.coordinator import HeatingCoordinator


def _entry(rooms, options=None):
    return MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_OUTDOOR_SENSOR: "sensor.outdoor_temperature",
            CONF_ROOMS: rooms,
        },
        options=options or {},
    )


@pytest.mark.asyncio
async def test_coordinator_calculates_weighted_night_diagnostics(hass):
    rooms = [
        {
            "entity_id": "sensor.living_room_temperature",
            "name": "Living Room",
            "day": 21,
            "night": 15,
            "weight": 3,
        },
        {
            "entity_id": "sensor.bedroom_temperature",
            "name": "Bedroom",
            "day": 20,
            "night": 16,
            "weight": 1,
        },
    ]
    entry = _entry(
        rooms,
        {
            "occupants": ["person.example_resident"],
            "night_entity": "input_boolean.night_mode",
        },
    )
    entry.add_to_hass(hass)

    hass.states.async_set("sensor.living_room_temperature", "13")
    hass.states.async_set("sensor.bedroom_temperature", "14")
    hass.states.async_set("sensor.outdoor_temperature", "6")
    hass.states.async_set("input_boolean.night_mode", "on")
    hass.states.async_set("person.example_resident", "home")

    coordinator = HeatingCoordinator(hass, entry)
    data = await coordinator._async_update_data()

    assert data["comfort_score"] == 80.0
    assert data["heat_demand"] is True
    assert data["strategy"] == "heat_pump"
    assert data["outdoor"] == 6.0
    assert data["occupied"] is True
    assert data["occupancy_known"] is True
    assert data["profile"] == "Home"
    assert data["rooms"]["Living Room"]["target"] == 15
    assert data["rooms"]["Bedroom"]["target"] == 16


@pytest.mark.asyncio
async def test_coordinator_rejects_missing_and_invalid_readings(hass):
    rooms = [
        {
            "entity_id": "sensor.missing",
            "name": "Missing",
            "day": 21,
            "night": 16,
            "weight": 1,
        },
        {
            "entity_id": "sensor.unknown",
            "name": "Unknown",
            "day": 21,
            "night": 16,
            "weight": 1,
        },
        {
            "entity_id": "sensor.text",
            "name": "Text",
            "day": 21,
            "night": 16,
            "weight": 1,
        },
        {
            "entity_id": "sensor.nan",
            "name": "NaN",
            "day": 21,
            "night": 16,
            "weight": 1,
        },
        {
            "entity_id": "sensor.infinity",
            "name": "Infinity",
            "day": 21,
            "night": 16,
            "weight": 1,
        },
    ]
    entry = _entry(rooms)
    entry.add_to_hass(hass)
    hass.states.async_set("sensor.unknown", "unknown")
    hass.states.async_set("sensor.text", "not-a-temperature")
    hass.states.async_set("sensor.nan", "nan")
    hass.states.async_set("sensor.infinity", "inf")
    hass.states.async_set("sensor.outdoor_temperature", "unavailable")

    coordinator = HeatingCoordinator(hass, entry)
    data = await coordinator._async_update_data()

    assert data["comfort_score"] is None
    assert data["heat_demand"] is False
    assert data["strategy"] == "unavailable"
    assert data["outdoor"] is None
    assert data["rooms"] == {}


@pytest.mark.asyncio
async def test_coordinator_unknown_occupancy_and_manual_off_profile(hass):
    rooms = [
        {
            "entity_id": "sensor.living_room_temperature",
            "name": "Living Room",
            "day": 21,
            "night": 16,
            "weight": 1,
        }
    ]
    entry = _entry(
        rooms,
        {
            "occupants": ["person.example_resident"],
            "night_entity": "input_boolean.night_mode",
        },
    )
    entry.add_to_hass(hass)
    hass.states.async_set("sensor.living_room_temperature", "18")
    hass.states.async_set("sensor.outdoor_temperature", "-11")
    hass.states.async_set("person.example_resident", "unknown")

    coordinator = HeatingCoordinator(hass, entry)
    data = await coordinator._async_update_data()

    assert data["occupied"] is False
    assert data["occupancy_known"] is False
    assert data["profile"] == "Unknown"
    assert data["heat_demand"] is True
    assert data["strategy"] == "pellet_plus_heat_pump"

    coordinator.selected_mode = "Off"
    data = await coordinator._async_update_data()
    assert data["profile"] == "Off"
    assert data["heat_demand"] is False


@pytest.mark.asyncio
async def test_coordinator_missing_optional_entities_is_unknown(hass):
    rooms = [
        {
            "entity_id": "sensor.living_room_temperature",
            "name": "Living Room",
            "day": 21,
            "night": 16,
            "weight": 1,
        }
    ]
    entry = _entry(rooms)
    entry.add_to_hass(hass)
    hass.states.async_set("sensor.living_room_temperature", "20")
    hass.states.async_set("sensor.outdoor_temperature", "4")

    coordinator = HeatingCoordinator(hass, entry)
    data = await coordinator._async_update_data()

    assert data["occupied"] is False
    assert data["occupancy_known"] is False
    assert data["profile"] == "Unknown"
    assert data["rooms"]["Living Room"]["target"] == 21
