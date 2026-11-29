from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
)

async def async_setup_entry(
    hass,
    entry,
    async_add_entities,
):

    async_add_entities(
        [
            HeatDemandSensor()
        ]
    )


class HeatDemandSensor(
    BinarySensorEntity
):

    _attr_name = (
        "Smart Heating Demand"
    )

    @property
    def is_on(self):
        return self.coordinator.data["heat_demand"]

