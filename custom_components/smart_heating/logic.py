"""Pure calculations for Smart Heating diagnostics."""

import math


def valid_temperature(value):
    """Accept only finite numeric readings."""
    try:
        value = float(value)
    except (ValueError, TypeError, OverflowError):
        return None
    return value if math.isfinite(value) else None


def comfort_and_error(readings):
    """Return comfort from absolute errors, demand from signed weighted errors."""
    readings = [(error, weight) for error, weight in readings if weight > 0]
    total = sum(weight for _, weight in readings)
    if total <= 0:
        return None, None
    signed = sum(error * weight for error, weight in readings) / total
    absolute = sum(abs(error) * weight for error, weight in readings) / total
    return round(max(0, 100 - 10 * absolute), 1), signed


def hysteresis_demand(error, previous, on_threshold=0.5, off_threshold=0.2):
    """Hold demand until error drops below off threshold; fail off on no data."""
    if error is None:
        return False
    return error > (off_threshold if previous else on_threshold)


def heating_strategy(outdoor):
    """No strategy is recommended if outdoor sensing fails."""
    if outdoor is None:
        return "unavailable"
    if outdoor > 5:
        return "heat_pump"
    if outdoor > -10:
        return "pellet_priority"
    return "pellet_plus_heat_pump"
