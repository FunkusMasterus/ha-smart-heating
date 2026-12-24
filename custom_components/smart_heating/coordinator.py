"""Compute read-only heating diagnostics from Home Assistant sensors."""

import logging
from datetime import timedelta

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import CONF_OUTDOOR_SENSOR, CONF_ROOMS
from .logic import (
    comfort_and_error,
    heating_strategy,
    hysteresis_demand,
    valid_temperature,
)

_LOGGER = logging.getLogger(__name__)


class HeatingCoordinator(DataUpdateCoordinator):
    """Calculate diagnostics; never actuate equipment."""

    def __init__(self, hass, config_entry):
        self.selected_mode = "Auto"
        self._previous_demand = False
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name="Smart Heating",
            update_interval=timedelta(minutes=1),
        )

    async def _async_update_data(self):
        """Read the configured state and calculate heating diagnostics."""
        rooms = self.config_entry.options.get(
            CONF_ROOMS, self.config_entry.data.get(CONF_ROOMS, [])
        )
        occupants = self.config_entry.options.get("occupants", [])
        night_entity = self.config_entry.options.get("night_entity")
        night_state = (
            self.hass.states.get(night_entity) if night_entity else None
        )
        is_night = night_state is not None and night_state.state == "on"

        occupied = False
        occupancy_known = bool(occupants)
        for entity_id in occupants:
            state = self.hass.states.get(entity_id)
            if state is None or state.state in ("unknown", "unavailable"):
                occupancy_known = False
            elif state.state == "home":
                occupied = True
        # Unknown occupancy must not silently become Away.
        auto_profile = "Home" if occupied else ("Away" if occupancy_known else "Unknown")
        profile = auto_profile if self.selected_mode == "Auto" else self.selected_mode

        room_data = {}
        readings = []
        for room in rooms:
            entity_id = room["entity_id"]
            state = self.hass.states.get(entity_id)
            current = valid_temperature(state.state) if state is not None else None
            if current is None:
                _LOGGER.warning("Room temperature unavailable or invalid: %s", entity_id)
                continue
            target = valid_temperature(room["night"] if is_night else room["day"])
            weight = valid_temperature(room["weight"])
            if target is None or weight is None or weight <= 0:
                _LOGGER.warning("Invalid target or weight for room: %s", entity_id)
                continue
            error = target - current
            readings.append((error, weight))
            room_data[room["name"]] = {
                "entity_id": entity_id,
                "current": current,
                "target": target,
                "error": round(error, 1),
            }

        comfort_score, weighted_error = comfort_and_error(readings)
        requested = hysteresis_demand(weighted_error, self._previous_demand)
        # Demand is diagnostic only. Off suppresses it; manual profiles other
        # than Off do not change the configured room target temperatures.
        if profile == "Off":
            requested = False
        self._previous_demand = requested

        outdoor_state = self.hass.states.get(self.config_entry.data[CONF_OUTDOOR_SENSOR])
        outdoor = valid_temperature(outdoor_state.state) if outdoor_state else None
        strategy = heating_strategy(outdoor)
        if outdoor is None:
            _LOGGER.warning("Outdoor temperature unavailable; strategy is unavailable")

        _LOGGER.debug(
            "Comfort=%s Demand=%s Strategy=%s Occupied=%s Profile=%s",
            comfort_score, requested, strategy, occupied, profile,
        )
        return {
            "comfort_score": comfort_score,
            "heat_demand": requested,
            "strategy": strategy,
            "outdoor": outdoor,
            "occupied": occupied,
            "occupancy_known": occupancy_known,
            "profile": profile,
            "rooms": room_data,
        }
