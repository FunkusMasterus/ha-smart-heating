from datetime import timedelta

from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
)

from .const import ROOMS

class HeatingCoordinator(
    DataUpdateCoordinator,
):

    async def _async_update_data(self):

        room_data = {}

        total_weight = 0
        weighted_error = 0

        night = (
            self.hass.states.get(
                "input_boolean.night_mode"
            )
        )

        is_night = (
            night
            and night.state == "on"
        )

        for room, cfg in ROOMS.items():

            state = self.hass.states.get(
                cfg["sensor"]
            )

            if not state:
                continue

            current = float(state.state)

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
                "error": error,
            }

        comfort_score = max(
            0,
            100 - abs(weighted_error * 5)
        )

        outdoor = float(
            self.hass.states.get(
                self.config_entry.data[
                    "outdoor_sensor"
                ]
            ).state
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
