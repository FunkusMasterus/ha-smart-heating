from homeassistant.components.sensor import (
    SensorEntity,
)

from .const import DOMAIN

async def async_setup_entry(
    hass,
    entry,
    async_add_entities,
):

    coordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        [
            ComfortScoreSensor(
                coordinator
            ),
            StrategySensor(
                coordinator
            ),
        ]
    )


class ComfortScoreSensor(
    SensorEntity
):

    _attr_name = (
        "Smart Heating Comfort Score"
    )

    def __init__(self, coordinator):
        self.coordinator = coordinator

    @property
    def native_value(self):
        return self.coordinator.data[
            "smart_heating_comfort_score"
        ]



class StrategySensor(
    SensorEntity
):

    _attr_name = (
        "Smart Heating Strategy"
    )

    def __init__(self, coordinator):
        self.coordinator = coordinator

    @property
    def native_value(self):
        return self.coordinator.data[
            "smart_heating_strategy"
        ]
