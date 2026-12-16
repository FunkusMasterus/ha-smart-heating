import logging
from datetime import timedelta

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import CONF_OUTDOOR_SENSOR, CONF_ROOMS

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
        """Fetch and calculate heating data from configured room sensors."""
        room_data = {}
        total_weight = 0
        weighted_error = 0

        #
        # Determine if the home is occupied.
        #
        # The house is considered occupied if
        # either Jeff or Tammy is home.
        #

        jeff = self.hass.states.get(
            "person.jeff"
        )

        tammy = self.hass.states.get(
            "person.tammy"
        )

        occupied = (
            (jeff and jeff.state == "home")
            or
            (tammy and tammy.state == "home")
        )

        #
        # Determine active profile.
        #
        # Future versions will add:
        #
        # - Sleep
        # - Vacation
        # - Eco Shift
        # - Forecast Preheat
        #

        if occupied:
            profile = "Home"
        else:
            profile = "Away"


        night = self.hass.states.get("input_boolean.night_mode")
        is_night = night is not None and night.state == "on"
        rooms = self.config_entry.options.get(
            CONF_ROOMS,
            self.config_entry.data.get(CONF_ROOMS, []),
        )

        for room in rooms:
            entity_id = room["entity_id"]
            state = self.hass.states.get(entity_id)
            if state is None:
                _LOGGER.warning("Room sensor not found: %s", entity_id)
                continue

            try:
                current = float(state.state)
            except (ValueError, TypeError):
                _LOGGER.warning(
                    "Invalid temperature value from %s: %s",
                    entity_id,
                    state.state,
                )
                continue

            target = room["night"] if is_night else room["day"]
            weight = room["weight"]
            error = target - current
            weighted_error += error * weight
            total_weight += weight
            room_data[room["name"]] = {
                "entity_id": entity_id,
                "current": current,
                "target": target,
                "error": round(error, 1),
            }

        if total_weight > 0:
            weighted_error /= total_weight

        comfort_score = max(0, min(100, 100 - abs(weighted_error * 10)))

        outdoor_entity = self.hass.states.get(
            self.config_entry.data[CONF_OUTDOOR_SENSOR]
        )
        outdoor = 0.0
        if outdoor_entity:
            try:
                outdoor = float(outdoor_entity.state)
            except (ValueError, TypeError):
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

        #
        # Debug logging.
        #
        # Helps us understand what the
        # controller is thinking.
        #

        _LOGGER.debug(
            (
                "Comfort=%s "
                "Demand=%s "
                "Strategy=%s "
                "Occupied=%s "
                "Profile=%s"
            ),
            round(comfort_score, 1),
            weighted_error > 0.5,
            strategy,
            occupied,
            profile,
        )        
        
        return {
            "comfort_score": round(
                comfort_score,
                1,
            ),
            "heat_demand": (
                weighted_error > 0.5
            ),
            "strategy": strategy,
            "outdoor": outdoor,
            "occupied": occupied,
            "profile": profile,
            "rooms": room_data,
        }
