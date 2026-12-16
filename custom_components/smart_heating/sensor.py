from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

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
                coordinator,
                entry,
            ),
            StrategySensor(
                coordinator,
                entry,
            ),
            ProfileSensor(
                coordinator,
                entry,
            ),
        ]
    )


class ComfortScoreSensor(
    CoordinatorEntity,
    SensorEntity,
):
    def __init__(
        self,
        coordinator,
        entry,
    ):
        super().__init__(coordinator)

        self._attr_name = (
            "Smart Heating Comfort Score"
        )

        self._attr_unique_id = (
            f"{entry.entry_id}_comfort_score"
        )

    @property
    def native_value(self):
        return self.coordinator.data.get(
            "comfort_score"
        )


class StrategySensor(
    CoordinatorEntity,
    SensorEntity,
):
    def __init__(
        self,
        coordinator,
        entry,
    ):
        super().__init__(coordinator)

        self._attr_name = (
            "Smart Heating Strategy"
        )

        self._attr_unique_id = (
            f"{entry.entry_id}_strategy"
        )

    @property
    def native_value(self):
        return self.coordinator.data.get(
            "strategy"
        )
class ProfileSensor(
    CoordinatorEntity,
    SensorEntity,
):
    """Current heating profile."""

    def __init__(
        self,
        coordinator,
        entry,
    ):
        super().__init__(coordinator)

        self._attr_name = (
            "Smart Heating Profile"
        )

        self._attr_unique_id = (
            f"{entry.entry_id}_profile"
        )

        self._attr_icon = (
            "mdi:account-home"
        )

    @property
    def native_value(self):

        return self.coordinator.data.get(
            "profile"
        )
