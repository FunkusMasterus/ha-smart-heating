"""Regression tests for the Smart Heating configuration flow."""

import pytest
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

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


@pytest.mark.asyncio
@pytest.mark.usefixtures("enable_custom_integrations")
async def test_initial_setup_form_and_heating_entity_selection(hass: HomeAssistant):
    flow_id, result = await _start_flow(hass)

    assert result["step_id"] == "user"
    schema_keys = {key.schema: key for key in result["data_schema"].schema}
    assert set(schema_keys) == {
        CONF_HEAT_PUMP,
        CONF_PELLET_STOVE,
        CONF_OUTDOOR_SENSOR,
    }
    for key in schema_keys.values():
        assert key.default is vol.UNDEFINED

    result = await _submit_heating_entities(hass, flow_id)
    assert result["step_id"] == "room"

    result = await hass.config_entries.flow.async_configure(
        flow_id, user_input=_room("Living Room", "sensor.living_room_temperature")
    )
    result = await hass.config_entries.flow.async_configure(
        flow_id, user_input={"next_step_id": "finish"}
    )

    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_HEAT_PUMP] == "climate.heat_pump"
    assert result["data"][CONF_PELLET_STOVE] == "switch.pellet_stove"
    assert result["data"][CONF_OUTDOOR_SENSOR] == "sensor.outdoor_temperature"


@pytest.mark.asyncio
@pytest.mark.usefixtures("enable_custom_integrations")
async def test_options_flow_menu_and_existing_rooms(hass: HomeAssistant):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Smart Heating",
        data={
            CONF_HEAT_PUMP: "climate.heat_pump",
            CONF_PELLET_STOVE: "switch.pellet_stove",
            CONF_OUTDOOR_SENSOR: "sensor.outdoor_temperature",
            CONF_ROOMS: [
                {
                    "entity_id": "sensor.living_room_temperature",
                    "name": "Living Room",
                    "day": 21,
                    "night": 16,
                    "weight": 1,
                }
            ],
        },
        options={
            "occupants": ["person.example_resident"],
            "night_entity": "input_boolean.night_mode",
            "preserved_setting": "keep",
        },
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == FlowResultType.MENU
    assert result["step_id"] == "init"
    assert set(result["menu_options"]) == {
        "add_room",
        "edit_room",
        "remove_room",
        "presence",
        "finish",
    }

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"next_step_id": "presence"}
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "presence"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input={
            "occupants": [
                "person.example_resident",
                "person.example_guest",
            ],
            "night_entity": "input_boolean.custom_night",
        },
    )
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"next_step_id": "add_room"}
    )
    assert result["step_id"] == "add_room"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input=_room("Bedroom", "sensor.bedroom_temperature"),
    )
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"next_step_id": "edit_room"}
    )
    assert result["step_id"] == "edit_room"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"room": "0"}
    )
    assert result["step_id"] == "edit_room_details"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input=_room("Living Room Updated", "sensor.living_room_temperature"),
    )
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"next_step_id": "remove_room"}
    )
    assert result["step_id"] == "remove_room"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"room": "1"}
    )
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"next_step_id": "finish"}
    )
    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert result["data"]["occupants"] == [
        "person.example_resident",
        "person.example_guest",
    ]
    assert result["data"]["night_entity"] == "input_boolean.custom_night"
    assert result["data"]["preserved_setting"] == "keep"
    assert result["data"][CONF_ROOMS] == [
        {
            "entity_id": "sensor.living_room_temperature",
            "name": "Living Room Updated",
            "day": 21,
            "night": 16,
            "weight": 1,
        }
    ]
