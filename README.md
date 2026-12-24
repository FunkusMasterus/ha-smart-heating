# Smart Heating

Home Assistant custom integration providing **read-only heating diagnostics**: heating demand, temperature comfort, strategy and operating profile. **It does not switch heating equipment.**

## Installation

Install through HACS as a custom repository, or copy `custom_components/smart_heating` into your Home Assistant `config/custom_components` directory. Restart Home Assistant, then add **Smart Heating** from **Settings > Devices & services**.

## Initial setup

Select:

- A compatible climate entity for the heat pump.
- A compatible switch entity for the heating or pellet source.
- A valid outdoor-temperature sensor.

These selectors contain no preselected personal entity IDs. You choose the entities in your own Home Assistant installation.

Example illustrative entities include `climate.example_heat_pump`, `switch.example_heating_switch`, and `sensor.outdoor_temperature`.

## Rooms

Add at least one room with a temperature sensor, room name, day target, night target and positive weight. Use **Add another room** to add more rooms, or **Finish setup** to create the integration entry.

Manage rooms from the integration **Options** menu. The options flow supports adding, editing and removing rooms, and preserves rooms not changed during a session.

Example room sensors include `sensor.living_room_temperature`.

## Occupancy and night mode

In **Options**, configure optional person entities and one optional `input_boolean` night-mode entity. Example entities include `person.example_resident` and `input_boolean.night_mode`.

No occupants or night-mode entity are assumed by default. Missing occupancy configuration produces the `Unknown` profile. Missing night-mode configuration selects the day target.

Existing installations keep their configured occupancy and night-mode entities. Legacy installations that have never configured occupancy no longer receive personal fallback entity assumptions.

## Diagnostic calculations

`Auto` displays `Home` when a configured occupant is home, `Away` when occupancy is known and nobody is home, or `Unknown` when occupancy is missing or unavailable. Manual profile selections override the label, but only `Off` changes the diagnostic heat-demand result.

The diagnostic strategy labels are `heat_pump` above 5 °C, `pellet_priority` above -10 °C through 5 °C, and `pellet_plus_heat_pump` at -10 °C and below. Missing outdoor data produces `unavailable` rather than assuming 0 °C.

Invalid room-temperature readings are excluded. When no valid rooms remain the comfort score is unknown and heat demand is off. Comfort uses weighted *absolute* temperature errors. Demand uses signed weighted error with 0.5 °C on and 0.2 °C off hysteresis.

**Safety:** These are read-only diagnostic signals, not certified control or safety interlocks. The integration does not switch heating equipment. Do not connect outputs directly to equipment without appropriate independent protection and testing.

## Testing

Create a virtual environment and install the test dependencies:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-test.txt
```

Run the complete configuration-flow and pure-calculation suite with:

```bash
python -m pytest
```

To run the pure calculation tests only:

```bash
python -m pytest tests/test_logic.py
```

To run configuration-flow tests only:

```bash
python -m pytest tests/test_config_flow.py
```

The test dependency set currently runs against Home Assistant 2025.1.4. Compatibility with Home Assistant 2026.12.2 has not yet been verified.
