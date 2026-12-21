"""Regression tests for the Smart Heating configuration flow."""

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.smart_heating.config_flow import SmartHeatingConfigFlow
from custom_components.smart_heating.const import (
    CONF_HEAT_PUMP,
    CONF_OUTDOOR_SENSOR,
    CONF_PELLET_STOVE,
    CONF_ROOMS,
    DOMAIN,
)


def _assert_supported_step(result):
    if result["type"] in (FlowResultType.FORM, FlowResultType.MENU):
        assert hasattr(
            SmartHeatingConfigFlow, f"async_step_{result['step_id']}"
        )


async def _start_flow(hass: HomeAssistant):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] == FlowResultType.FORM
    _assert_supported_step(result)
    return result["flow_id"], result


async def _submit_heating_entities(hass: HomeAssistant, flow_id: str):
    result = await hass.config_entries.flow.async_configure(
        flow_id,
        user_input={
            CONF_HEAT_PUMP: "climate.heat_pump",
            CONF_PELLET_STOVE: "switch.pellet_stove",
            CONF_OUTDOOR_SENSOR: "sensor.outdoor_temperature",
        },
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "room"
    _assert_supported_step(result)
    return result


def _room(name: str, entity_id: str):
    return {
        "room_entity": entity_id,
        "room_name": name,
        "day_target": 21,
        "night_target": 16,
        "weight": 1,
    }


@pytest.mark.asyncio
@pytest.mark.usefixtures("enable_custom_integrations")
async def test_room_setup_adds_rooms_and_finishes(hass: HomeAssistant):
    flow_id, _ = await _start_flow(hass)
    await _submit_heating_entities(hass, flow_id)

    result = await hass.config_entries.flow.async_configure(
        flow_id, user_input=_room("", "sensor.living_room_temperature")
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "room"
    assert result["errors"] == {"room_name": "required"}
    _assert_supported_step(result)

    result = await hass.config_entries.flow.async_configure(
        flow_id, user_input=_room("Living Room", "sensor.living_room_temperature")
    )
    assert result["type"] == FlowResultType.MENU
    assert result["step_id"] == "room_options"
    assert result["menu_options"] == ["add_room", "finish"]
    _assert_supported_step(result)

    result = await hass.config_entries.flow.async_configure(
        flow_id, user_input={"next_step_id": "add_room"}
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "add_room"
    _assert_supported_step(result)

    result = await hass.config_entries.flow.async_configure(
        flow_id, user_input=_room("", "sensor.bedroom_temperature")
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "add_room"
    assert result["errors"] == {"room_name": "required"}
    _assert_supported_step(result)

    result = await hass.config_entries.flow.async_configure(
        flow_id, user_input=_room("Bedroom", "sensor.bedroom_temperature")
    )
    assert result["type"] == FlowResultType.MENU
    assert result["step_id"] == "room_options"
    _assert_supported_step(result)

    result = await hass.config_entries.flow.async_configure(
        flow_id, user_input={"next_step_id": "finish"}
    )
    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_ROOMS] == [
        {
            "entity_id": "sensor.living_room_temperature",
            "name": "Living Room",
            "day": 21,
            "night": 16,
            "weight": 1,
        },
        {
            "entity_id": "sensor.bedroom_temperature",
            "name": "Bedroom",
            "day": 21,
            "night": 16,
            "weight": 1,
        },
    ]
