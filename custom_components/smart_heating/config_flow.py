"""Configuration and options flow for Smart Heating."""

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    CONF_HEAT_PUMP,
    CONF_OUTDOOR_SENSOR,
    CONF_PELLET_STOVE,
    CONF_ROOMS,
    DOMAIN,
)


def _room_schema(room=None):
    """Build the form schema for a room."""
    room = room or {}
    entity_default = room.get("entity_id") if room.get("entity_id") else vol.UNDEFINED
    return vol.Schema(
        {
            vol.Required("room_entity", default=entity_default): EntitySelector(
                EntitySelectorConfig(domain="sensor")
            ),
            vol.Required("room_name", default=room.get("name", "")): str,
            vol.Required("day_target", default=room.get("day", 21)): vol.All(
                vol.Coerce(float), vol.Range(min=0, max=30)
            ),
            vol.Required("night_target", default=room.get("night", 16)): vol.All(
                vol.Coerce(float), vol.Range(min=0, max=30)
            ),
            vol.Required("weight", default=room.get("weight", 1)): vol.All(
                vol.Coerce(float), vol.Range(min=0.1, max=10)
            ),
        }
    )


def _room_from_input(user_input):
    """Convert form fields to stored room configuration."""
    return {
        "entity_id": user_input["room_entity"],
        "name": user_input["room_name"].strip(),
        "day": user_input["day_target"],
        "night": user_input["night_target"],
        "weight": user_input["weight"],
    }


def _room_selector(rooms):
    """Choose a configured room."""
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                {"value": str(index), "label": room["name"]}
                for index, room in enumerate(rooms)
            ],
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


class SmartHeatingConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle UI setup."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            self._base_data = user_input
            self._rooms = []
            return await self.async_step_room()
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_HEAT_PUMP, default="climate.heat_pump_controls"
                ): EntitySelector(EntitySelectorConfig(domain="climate")),
                vol.Required(
                    CONF_PELLET_STOVE, default="switch.rec_room_pellet_stove"
                ): EntitySelector(EntitySelectorConfig(domain="switch")),
                vol.Required(
                    CONF_OUTDOOR_SENSOR,
                    default="sensor.outside_halifax_shearwater_temperature",
                ): EntitySelector(EntitySelectorConfig(domain="sensor")),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_room(self, user_input=None):
        return await self._async_step_room(user_input, step_id="room")

    async def async_step_add_room(self, user_input=None):
        return await self._async_step_room(user_input, step_id="add_room")

    async def _async_step_room(self, user_input, step_id):
        if user_input is not None:
            room = _room_from_input(user_input)
            if not room["name"]:
                return self.async_show_form(
                    step_id=step_id,
                    data_schema=_room_schema(room),
                    errors={"room_name": "required"},
                )
            self._rooms.append(room)
            return await self.async_step_room_options()
        return self.async_show_form(step_id=step_id, data_schema=_room_schema())

    async def async_step_room_options(self, user_input=None):
        """Show menu to add another room or finish setup."""
        return self.async_show_menu(
            step_id="room_options", menu_options=["add_room", "finish"]
        )

    async def async_step_finish(self, user_input=None):
        return self.async_create_entry(
            title="Smart Heating", data={**self._base_data, CONF_ROOMS: self._rooms}
        )

    @staticmethod
    def async_get_options_flow(config_entry):
        return SmartHeatingOptionsFlow()


class SmartHeatingOptionsFlow(config_entries.OptionsFlow):
    """Manage room configuration and occupancy sources."""

    def _ensure_init(self):
        if not hasattr(self, "_options"):
            self._options = dict(self.config_entry.options)
            self._rooms = [
                dict(room)
                for room in self.config_entry.options.get(
                    CONF_ROOMS, self.config_entry.data.get(CONF_ROOMS, [])
                )
            ]
            self._room_index = None

    async def async_step_init(self, user_input=None):
        self._ensure_init()
        return self.async_show_menu(
            step_id="init",
            menu_options=[
                "add_room", "edit_room", "remove_room", "presence", "finish"
            ],
        )

    async def async_step_presence(self, user_input=None):
        """Select tracked persons and night-mode boolean."""
        self._ensure_init()
        if user_input is not None:
            self._options["occupants"] = user_input["occupants"]
            self._options["night_entity"] = user_input["night_entity"]
            return await self.async_step_init()
        schema = vol.Schema(
            {
                vol.Required(
                    "occupants",
                    default=self._options.get(
                        "occupants", ["person.jeff", "person.tammy"]
                    ),
                ): EntitySelector(EntitySelectorConfig(domain="person", multiple=True)),
                vol.Required(
                    "night_entity",
                    default=self._options.get("night_entity", "input_boolean.night_mode"),
                ): EntitySelector(EntitySelectorConfig(domain="input_boolean")),
            }
        )
        return self.async_show_form(step_id="presence", data_schema=schema)

    async def async_step_add_room(self, user_input=None):
        self._ensure_init()
        if user_input is not None:
            room = _room_from_input(user_input)
            if not room["name"]:
                return self.async_show_form(
                    step_id="add_room",
                    data_schema=_room_schema(room),
                    errors={"room_name": "required"},
                )
            self._rooms.append(room)
            return await self.async_step_init()
        return self.async_show_form(step_id="add_room", data_schema=_room_schema())

    async def async_step_edit_room(self, user_input=None):
        self._ensure_init()
        if not self._rooms:
            return await self.async_step_init()
        if user_input is not None:
            self._room_index = int(user_input["room"])
            return await self.async_step_edit_room_details()
        return self.async_show_form(
            step_id="edit_room",
            data_schema=vol.Schema({vol.Required("room"): _room_selector(self._rooms)}),
        )

    async def async_step_edit_room_details(self, user_input=None):
        self._ensure_init()
        current_room = self._rooms[self._room_index]
        if user_input is not None:
            room = _room_from_input(user_input)
            if not room["name"]:
                return self.async_show_form(
                    step_id="edit_room_details",
                    data_schema=_room_schema(current_room),
                    errors={"room_name": "required"},
                )
            self._rooms[self._room_index] = room
            return await self.async_step_init()
        return self.async_show_form(
            step_id="edit_room_details", data_schema=_room_schema(current_room)
        )

    async def async_step_remove_room(self, user_input=None):
        self._ensure_init()
        if not self._rooms:
            return await self.async_step_init()
        if user_input is not None:
            self._rooms.pop(int(user_input["room"]))
            return await self.async_step_init()
        return self.async_show_form(
            step_id="remove_room",
            data_schema=vol.Schema({vol.Required("room"): _room_selector(self._rooms)}),
        )

    async def async_step_finish(self, user_input=None):
        self._ensure_init()
        self._options[CONF_ROOMS] = self._rooms
        return self.async_create_entry(title="", data=self._options)
