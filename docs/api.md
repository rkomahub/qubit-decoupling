# Library API

[README](../README.md) · [Physical model](theory.md)

Times are in seconds, detunings in radians per second, and phases in radians. Evolution functions expect a normalized single-qubit QuTiP ket and return a new ket. They do not modify the supplied state.

## Evolution

Import from `qubit_decoupling.evolution`.

- `free_evolution_phase(detuning, duration)` returns the unwrapped phase `detuning * duration`. Duration must be non-negative.

- `free_evolution_state(initial_state, detuning, duration)` returns the final state under constant detuning. Duration must be non-negative.

- `evolve_with_pulses(initial_state, detuning, duration, pulse_times)` returns the final state under constant detuning with ideal instantaneous X pulses. Pulse times must be strictly increasing and strictly inside the duration. An empty sequence gives free evolution.

- `piecewise_evolution_state(initial_state, time_edges, detunings, pulse_times=())` returns the final state under piecewise-constant detuning. Time edges must be finite, one-dimensional, strictly increasing, and start at zero. Supply one finite detuning per interval. Pulse times must be finite, strictly increasing, and inside the full evolution interval. The default is no pulses. A pulse at a detuning boundary is applied between the two intervals.

Invalid durations or pulse schedules raise `ValueError`. State normalization and dimensionality are assumptions of the interface, not explicit validation. Constant-detuning evolution requires finite detuning and duration, non-finite values raise `ValueError`.

## Pulse sequences

Each function returns a one-dimensional NumPy array of pulse times.

- `qubit_decoupling.sequences.hahn.hahn_pulse_times(duration)`: one pulse at half the positive duration.

- `qubit_decoupling.sequences.cpmg.cpmg_pulse_times(duration, pulse_count)`: CPMG timing with half-length initial and final delays.

- `qubit_decoupling.sequences.udd.udd_pulse_times(duration, pulse_count)`: non-uniform Uhrig timing.

Durations must be finite and positive. Pulse counts must be positive Python integers; booleans are rejected. Invalid types raise `TypeError`, and non-positive values raise `ValueError`. In the current ideal pure-dephasing model, all listed pulses act about x. Pulse-axis robustness against control errors is outside the model.

## Noise

Import `ou_noise` from `qubit_decoupling.noise`. 

`ou_noise(sample_count, time_step, strength, correlation_time, rng)` returns stationary zero-mean Ornstein–Uhlenbeck detunings.

- `sample_count`: positive Python integer.
- `time_step`: positive sampling interval in seconds.
- `strength`: non-negative stationary standard deviation in rad/s.
- `correlation_time`: positive correlation time in seconds.
- `rng`: NumPy random generator, such as `np.random.default_rng(42)`.

All numerical noise parameters must be finite, there are no default parameters or global random seed. The returned array contains one value per interval. Holding each value constant gives a total duration of `sample_count * time_step`. This holding procedure approximates continuous OU noise, although the samples themselves follow its exact transition distribution.

## Ensemble coherence

Import `ensemble_coherence` from `qubit_decoupling.coherence`.

`ensemble_coherence(states)` accepts a non-empty iterable of normalized single-qubit kets. It returns `(complex_coherence, magnitude)`.

States receive equal weights. Their density matrices are averaged first; complex coherence is twice the upper-right matrix element of the average and magnitude is its absolute value. Empty input raises `ValueError`.

Complex coherence is evaluated in the computational basis of the rotating frame. An ideal X pulse conjugates coherence without changing its magnitude. For an initial plus state, magnitude 1 represents full coherence and 0 represents complete ensemble dephasing. This quantity is not a general state fidelity.