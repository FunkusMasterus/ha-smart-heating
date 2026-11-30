from .coordinator import HeatingCoordinator
from .const import DOMAIN

PLATFORMS = [
    "sensor",
    "binary_sensor",
]

async def async_setup_entry(hass, entry):

    coordinator = HeatingCoordinator(
        hass=hass,
        config_entry=entry,
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(
        entry,
        PLATFORMS,
    )

    return True

