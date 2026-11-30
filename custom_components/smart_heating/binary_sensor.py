# Import Home Assistant binary sensor support
from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
)

# Allows the entity to automatically update
# whenever the coordinator updates
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
)

# Domain constant
from .const import DOMAIN


async def async_setup_entry(
    hass,
    entry,
    async_add_entities,
):
    """Create binary sensors."""

    coordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        [
            HeatDemandSensor(
                coordinator,
                entry,
            )
        ]
    )


class HeatDemandSensor(
    CoordinatorEntity,
    BinarySensorEntity,
):
    """Reports whether the house currently needs heat."""

    def __init__(
        self,
        coordinator,
        entry,
    ):
        super().__init__(coordinator)

        # Name shown in Home Assistant
        self._attr_name = (
            "Smart Heating Demand"
        )

        # Internal unique identifier
        self._attr_unique_id = (
            f"{entry.entry_id}_heat_demand"
        )

    @property
    def is_on(self):
        """
        Return True when heating is required.

        Coordinator calculates this value.
        """

        return self.coordinator.data.get(
            "heat_demand",
            False,
        )
