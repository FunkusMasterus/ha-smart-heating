from .coordinator import HeatingCoordinator
from .const import DOMAIN

#
# Platforms exposed by the integration.
#

PLATFORMS = [
    "sensor",
    "binary_sensor",
    "select",
]


async def async_setup_entry(hass, entry):
    """Set up the Smart Heating integration from a config entry."""
    coordinator = HeatingCoordinator(hass=hass, config_entry=entry)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass, entry):
    """Unload the integration platforms."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    hass.data[DOMAIN].pop(entry.entry_id)
    return True


async def async_reload_entry(hass, entry):
    """Reload after options have been changed."""
    await hass.config_entries.async_reload(entry.entry_id)
