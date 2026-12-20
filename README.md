# Smart Heating

Home Assistant custom integration providing **read-only heating diagnostics**: heating demand, temperature comfort, strategy and operating profile. **It does not switch heating equipment.**

## Installation

Add this repository as a custom HACS integration repository or copy `custom_components/smart_heating` into your Home Assistant configuration directory. Restart Home Assistant, then add Smart Heating from **Settings > Devices & services**.

## Configuration

Choose a heat-pump climate entity, pellet-stove switch entity and outdoor-temperature sensor. Add at least one room with a temperature sensor, a name, day/night targets and a positive weight. Manage rooms in integration options.

Existing installations default to `person.xxxxx`, `person.xxxxx`, and `input_boolean.night_mode`; the options flow supports changing these entities. `Auto` displays Home or Away depending on occupancy, or Unknown if occupancy is unknown. Manual selections override the profile label, but only `Off` changes calculated heat demand. Other manual modes do not yet adjust temperature targets.

The diagnostic strategy labels are `heat_pump` above 5 °C, `pellet_priority` above -10 °C through 5 °C, and `pellet_plus_heat_pump` at -10 °C and below. Missing outdoor data produces `unavailable` rather than assuming 0 °C.

Invalid room-temperature readings are excluded. When no valid rooms remain the comfort score is unknown and heat demand is off. Comfort uses weighted *absolute* temperature errors. Demand uses signed weighted error with 0.5 °C on and 0.2 °C off hysteresis.

**Safety:** These are diagnostic signals, not certified control or safety interlocks. Do not connect outputs directly to equipment without appropriate independent protection and testing.

## Testing

Run `python -m unittest discover -s tests` for pure-calculation regression tests. Deployment still requires testing against the Home Assistant version and connected devices.
