import numpy as np
import qutip as qt


def free_evolution_phase(detuning, duration):
    """Return phase in radians for constant detuning (rad/s) and duration (s)."""
    if not np.isfinite(detuning) or not np.isfinite(duration):
        raise ValueError("detuning and duration must be finite")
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


def piecewise_evolution_state(initial_state, time_edges, detunings, pulse_times=()):
    """Evolve with one constant detuning per interval, times are in seconds."""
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

    pulse_times = np.asarray(pulse_times, dtype=float)
    duration = time_edges[-1]

    if pulse_times.ndim != 1 or not np.all(np.isfinite(pulse_times)):
        raise ValueError("pulse_times must be a finite one-dimensional array")
    if (
        np.any(pulse_times <= 0)
        or np.any(pulse_times >= duration)
        or np.any(np.diff(pulse_times) <= 0)
    ):
        raise ValueError("pulse times must be increasing and inside duration")

    # Split evolution at every noise change and pulse.
    events = np.union1d(time_edges, pulse_times)
    state = initial_state

    for start, end in zip(events[:-1], events[1:]):
        interval = np.searchsorted(time_edges, start, side="right") - 1
        state = free_evolution_state(state, detunings[interval], end - start)

        if np.any(pulse_times == end):
            state = qt.sigmax() * state

    return state
