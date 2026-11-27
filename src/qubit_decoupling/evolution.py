import numpy as np
import qutip as qt


def free_evolution_phase(detuning, duration):
    """Return phase in radians for constant detuning (rad/s) and duration (s)."""
    if duration < 0:
        raise ValueError("duration must be non-negative")

    return detuning * duration


def free_evolution_state(initial_state, detuning, duration):
    """Evolve a qubit state with detuning in rad/s and duration in seconds."""
    phase = free_evolution_phase(detuning, duration)
    propagator = (-0.5j * phase * qt.sigmaz()).expm()

    return propagator * initial_state


def evolve_with_pulses(initial_state, detuning, duration, pulse_times):
    """Evolve a qubit under constant detuning with instantaneous X pulses."""
    if duration < 0:
        raise ValueError("duration must be non-negative")

    pulse_times = tuple(pulse_times)
    previous_time = 0.0

    for pulse_time in pulse_times:
        if not previous_time < pulse_time < duration:
            raise ValueError("pulse times must be increasing and inside duration")
        previous_time = pulse_time

    state = initial_state
    previous_time = 0.0

    for pulse_time in pulse_times:
        state = free_evolution_state(state, detuning, pulse_time - previous_time)
        state = qt.sigmax() * state
        previous_time = pulse_time

    return free_evolution_state(state, detuning, duration - previous_time)


def piecewise_evolution_state(initial_state, time_edges, detunings):
    """Evolve with one constant detuning per interval; times are in seconds."""
    time_edges = np.asarray(time_edges, dtype=float)
    detunings = np.asarray(detunings, dtype=float)

    if time_edges.ndim != 1 or detunings.ndim != 1:
        raise ValueError("time_edges and detunings must be one-dimensional")
    if len(detunings) < 1 or len(time_edges) != len(detunings) + 1:
        raise ValueError("provide one detuning per time interval")
    if not np.all(np.isfinite(time_edges)) or not np.all(np.isfinite(detunings)):
        raise ValueError("times and detunings must be finite")
    if time_edges[0] != 0 or np.any(np.diff(time_edges) <= 0):
        raise ValueError("time_edges must start at zero and strictly increase")

    state = initial_state
    for detuning, duration in zip(detunings, np.diff(time_edges)):
        state = free_evolution_state(state, detuning, duration)

    return state
