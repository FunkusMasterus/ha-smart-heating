import logging

from datetime import timedelta

from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
)

from .const import ROOMS

_LOGGER = logging.getLogger(__name__)


class HeatingCoordinator(DataUpdateCoordinator):
    """Smart Heating coordinator."""

    def __init__(self, hass, config_entry):
        """Initialize coordinator."""

        self.config_entry = config_entry

        super().__init__(
            hass,
            _LOGGER,
            name="Smart Heating",
            update_interval=timedelta(minutes=1),
        )

    async def _async_update_data(self):
        """Fetch and calculate heating data."""

        room_data = {}

        total_weight = 0
        weighted_error = 0

        night = self.hass.states.get(
            "input_boolean.night_mode"
        )

        is_night = (
            night is not None
            and night.state == "on"
        )

        for room, cfg in ROOMS.items():

            state = self.hass.states.get(
                cfg["sensor"]
            )

            if state is None:
                _LOGGER.warning(
                    "Sensor not found: %s",
                    cfg["sensor"],
                )
                continue

            try:
                current = float(state.state)
            except (ValueError, TypeError):
                _LOGGER.warning(
                    "Invalid temperature value from %s: %s",
                    cfg["sensor"],
                    state.state,
                )
                continue

            target = (
                cfg["night"]
                if is_night
                else cfg["day"]
            )

            error = target - current

            weighted_error += (
                error * cfg["weight"]
            )

            total_weight += cfg["weight"]

            room_data[room] = {
                "current": current,
                "target": target,
                "error": round(error, 1),
            }

        if total_weight > 0:
            weighted_error = (
                weighted_error / total_weight
            )

        comfort_score = max(
            0,
            min(
                100,
                100 - abs(weighted_error * 10),
            ),
        )

        outdoor_entity = self.hass.states.get(
            self.config_entry.data[
                "outdoor_sensor"
            ]
        )

        outdoor = 0.0

        if outdoor_entity:
            try:
                outdoor = float(
                    outdoor_entity.state
                )
            except (
                ValueError,
                TypeError,
            ):
                _LOGGER.warning(
                    "Invalid outdoor temperature: %s",
                    outdoor_entity.state,
                )

        if outdoor > 5:
            strategy = "heat_pump"

        elif outdoor > -10:
            strategy = "pellet_priority"

        else:
            strategy = "pellet_plus_heat_pump"

        heat_demand = weighted_error > 0.5

        return {
            "comfort_score": round(
                comfort_score,
                1,
            ),
            "heat_demand": heat_demand,
            "strategy": strategy,
            "outdoor": outdoor,
            "rooms": room_data,
        }
