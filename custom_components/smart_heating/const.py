"""
Constants for Smart Heating.
"""

DOMAIN = "smart_heating"

CONF_HEAT_PUMP = "heat_pump"
CONF_PELLET_STOVE = "pellet_stove"
CONF_OUTDOOR_SENSOR = "outdoor_sensor"
CONF_ROOMS = "rooms"

#
# Heating modes
#

MODE_HOME = "Home"
MODE_AWAY = "Away"
MODE_VACATION = "Vacation"
MODE_ECOSHIFT = "Eco Shift"
MODE_EMERGENCY = "Emergency"
MODE_OFF = "Off"

HEATING_MODES = [
    MODE_HOME,
    MODE_AWAY,
    MODE_VACATION,
    MODE_ECOSHIFT,
    MODE_EMERGENCY,
    MODE_OFF,
]
