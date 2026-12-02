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
    """Build the form schema for adding or editing a room."""
    room = room or {}
    return vol.Schema(
        {
            vol.Required(
                "room_entity",
                default=room.get("entity_id"),
            ): EntitySelector(
                EntitySelectorConfig(domain="sensor")
            ),
            vol.Required(
                "room_name",
                default=room.get("name", ""),
            ): str,
            vol.Required(
                "day_target",
                default=room.get("day", 21),
            ): vol.All(vol.Coerce(float), vol.Range(min=0, max=35)),
            vol.Required(
                "night_target",
                default=room.get("night", 16),
            ): vol.All(vol.Coerce(float), vol.Range(min=0, max=35)),
            vol.Required(
                "weight",
                default=room.get("weight", 1),
            ): vol.All(vol.Coerce(float), vol.Range(min=0.1, max=10)),
        }
    )


def _room_from_input(user_input):
    """Convert form values into the stored room configuration."""
    return {
        "entity_id": user_input["room_entity"],
        "name": user_input["room_name"].strip(),
        "day": user_input["day_target"],
        "night": user_input["night_target"],
        "weight": user_input["weight"],
    }


def _room_selector(rooms):
    """Create a selector for choosing a configured room."""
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
    """Handle the Smart Heating config flow."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Configure heating equipment and outdoor sensor."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            self._base_data = user_input
            self._rooms = []
            return await self.async_step_room()

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_HEAT_PUMP,
                    default="climate.heat_pump_controls",
                ): EntitySelector(EntitySelectorConfig(domain="climate")),
                vol.Required(
                    CONF_PELLET_STOVE,
                    default="switch.rec_room_pellet_stove",
                ): EntitySelector(EntitySelectorConfig(domain="switch")),
                vol.Required(
                    CONF_OUTDOOR_SENSOR,
                    default="sensor.outside_halifax_shearwater_temperature",
                ): EntitySelector(EntitySelectorConfig(domain="sensor")),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_room(self, user_input=None):
        """Add a room's sensor, friendly name, targets, and weight."""
        if user_input is not None:
            room = _room_from_input(user_input)
            if not room["name"]:
                return self.async_show_form(
                    step_id="room",
                    data_schema=_room_schema(),
                    errors={"room_name": "required"},
                )
            self._rooms.append(room)
            return self.async_show_menu(
                step_id="room_options",
                menu_options=["add_room", "finish"],
            )

        return self.async_show_form(
            step_id="room",
            data_schema=_room_schema(),
        )

    async def async_step_add_room(self, user_input=None):
        """Menu action to add another room."""
        return await self.async_step_room(user_input)

    async def async_step_finish(self, user_input=None):
        """Create the integration entry with the configured rooms."""
        return self.async_create_entry(
            title="Smart Heating",
            data={**self._base_data, CONF_ROOMS: self._rooms},
        )

    @staticmethod
    def async_get_options_flow(config_entry):
        """Return the options flow for managing rooms."""
        return SmartHeatingOptionsFlow(config_entry)


class SmartHeatingOptionsFlow(config_entries.OptionsFlow):
    """Allow rooms and their friendly names to be managed after setup."""

    def __init__(self, config_entry):
        self._config_entry = config_entry
        self._rooms = [
            dict(room)
            for room in config_entry.options.get(
                CONF_ROOMS,
                config_entry.data.get(CONF_ROOMS, []),
            )
        ]
        self._room_index = None

    async def async_step_init(self, user_input=None):
        """Show room management actions."""
        return self.async_show_menu(
            step_id="init",
            menu_options=["add_room", "edit_room", "remove_room", "finish"],
        )

    async def async_step_add_room(self, user_input=None):
        """Add a room in integration options."""
        if user_input is not None:
            room = _room_from_input(user_input)
            if not room["name"]:
                return self.async_show_form(
                    step_id="add_room",
                    data_schema=_room_schema(),
                    errors={"room_name": "required"},
                )
            self._rooms.append(room)
            return await self.async_step_init()

        return self.async_show_form(
            step_id="add_room",
            data_schema=_room_schema(),
        )

    async def async_step_edit_room(self, user_input=None):
        """Choose a room to edit, then show its settings."""
        if not self._rooms:
            return await self.async_step_init()

        if user_input is not None:
            self._room_index = int(user_input["room"])
            return await self.async_step_edit_room_details()

        schema = vol.Schema(
            {vol.Required("room"): _room_selector(self._rooms)}
        )
        return self.async_show_form(
            step_id="edit_room",
            data_schema=schema,
        )

    async def async_step_edit_room_details(self, user_input=None):
        """Update a room's sensor or friendly name and targets."""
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
            step_id="edit_room_details",
            data_schema=_room_schema(current_room),
        )

    async def async_step_remove_room(self, user_input=None):
        """Remove a configured room."""
        if not self._rooms:
            return await self.async_step_init()

        if user_input is not None:
            self._rooms.pop(int(user_input["room"]))
            return await self.async_step_init()

        schema = vol.Schema(
            {vol.Required("room"): _room_selector(self._rooms)}
        )
        return self.async_show_form(
            step_id="remove_room",
            data_schema=schema,
        )

    async def async_step_finish(self, user_input=None):
        """Save room configuration."""
        return self.async_create_entry(
            title="",
            data={CONF_ROOMS: self._rooms},
        )
