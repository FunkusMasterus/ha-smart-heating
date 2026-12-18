# Reliability repairs (0.1.1)

- Filter invalid/non-finite temperatures and invalid room weights; no invented outdoor reading.
- Comfort uses weighted absolute deviations so hot/cold rooms do not cancel each other.
- Demand includes hysteresis and fails off when no usable rooms remain.
- Operating-mode select refreshes coordinator and persists the chosen option in HA restore state.
- Configurable presence and night-mode sources are provided through integration options.
- Updated documentation URL and documented limitations.
- Pure calculation regression tests added.

No direct heat-pump or pellet-stove commands are issued. Remaining work: HA runtime integration tests and temperature-control safety design before enabling equipment actuation.
