DOMAIN = "smart_heating"

CONF_HEAT_PUMP = "heat_pump"
CONF_PELLET_STOVE = "pellet_stove"
CONF_OUTDOOR_SENSOR = "outdoor_sensor"

DEFAULT_COMFORT_BIAS = 65

ROOMS = {
    "living_room": {
        "sensor": "sensor.living_room_current_temperature",
        "day": 21,
        "night": 16,
        "weight": 3,
    },
    "office": {
        "sensor": "sensor.office_thermostat_current_temperature",
        "day": 22,
        "night": 16,
        "weight": 3,
    },
    "rec_room": {
        "sensor": "sensor.rec_room_thermostat_current_temperature",
        "day": 21,
        "night": 16,
        "weight": 3,
    },
    "master_bedroom": {
        "sensor": "sensor.master_bedroom_thermostat_current_temperature",
        "day": 18,
        "night": 16,
        "weight": 1,
    },
}
