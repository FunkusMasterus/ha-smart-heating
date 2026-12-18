"""Heating profile selection for diagnostic mode only."""

from homeassistant.components.select import SelectEntity
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN, HEATING_MODES


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([HeatingModeSelect(coordinator, entry)])


class HeatingModeSelect(RestoreEntity, SelectEntity):
    """Select Auto or manual profile; no physical equipment control."""

    def __init__(self, coordinator, entry):
        self.coordinator = coordinator
        self._attr_name = "Smart Heating Mode"
        self._attr_unique_id = f"{entry.entry_id}_mode"
        self._attr_icon = "mdi:home-thermometer"
        self._attr_options = ["Auto", *HEATING_MODES]
        self._attr_current_option = "Auto"

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state in self.options:
            self._attr_current_option = last_state.state
        self.coordinator.selected_mode = self._attr_current_option
        await self.coordinator.async_request_refresh()

    async def async_select_option(self, option):
        if option not in self.options:
            raise ValueError(f"Unsupported heating mode: {option}")
        self._attr_current_option = option
        self.coordinator.selected_mode = option
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()
