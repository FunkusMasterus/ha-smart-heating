import voluptuous as vol

from homeassistant import config_entries

from .const import DOMAIN

class SmartHeatingConfigFlow(
    config_entries.ConfigFlow,
    domain=DOMAIN,
):

    VERSION = 1

    async def async_step_user(self, user_input=None):

    # Prevent multiple Smart Heating instances
        await self.async_set_unique_id("smart_heating")

    self._abort_if_unique_id_configured()

        if user_input is not None:
            return self.async_create_entry(
                title="Smart Heating",
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(
                    "heat_pump",
                    default="climate.heat_pump_controls"
                ): str,

                vol.Required(
                    "pellet_stove",
                    default="switch.rec_room_pellet_stove"
                ): str,

                vol.Required(
                    "outdoor_sensor",
                    default="sensor.outside_halifax_shearwater_temperature"
                ): str,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
        )
