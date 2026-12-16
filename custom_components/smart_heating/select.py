"""
Heating mode selector.
"""

from homeassistant.components.select import SelectEntity

from .const import (
    DOMAIN,
    HEATING_MODES,
)


async def async_setup_entry(
    hass,
    entry,
    async_add_entities,
):
    """Create select entities."""

    async_add_entities(
        [
            HeatingModeSelect(
                hass,
                entry,
            )
        ]
    )


class HeatingModeSelect(
    SelectEntity,
):
    """Heating mode selector."""

    def __init__(
        self,
        hass,
        entry,
    ):
        self.hass = hass

        self._attr_name = (
            "Smart Heating Mode"
        )

        self._attr_unique_id = (
            f"{entry.entry_id}_mode"
        )

        self._attr_icon = (
            "mdi:home-thermometer"
        )

        self._attr_options = (
            HEATING_MODES
        )

        self._current_option = "Home"

    @property
    def current_option(self):
        """Current selected mode."""
        return self._current_option

    async def async_select_option(
        self,
        option,
    ):
        """Change operating mode."""

        self._current_option = option

        self.async_write_ha_state()
