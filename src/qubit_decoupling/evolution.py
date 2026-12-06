"""Single-qubit evolution under pure dephasing and ideal X pulses.

Times are expressed in seconds, detunings in radians per second,
and phases in radians. Quantum states are described in the rotating frame.
"""

from itertools import pairwise

import numpy as np
import qutip as qt


def free_evolution_phase(detuning, duration):
    """Calculate the unwrapped phase accumulated under constant detuning.

    Parameters
    ----------
    detuning : float
        Finite angular-frequency offset in radians per second.
    duration : float
        Finite, non-negative evolution time in seconds.

    Returns
    -------
    float
        Accumulated relative phase in radians, without reduction modulo 2*pi.

    Raises
    ------
    ValueError
        If either input is non-finite or duration is negative.

    Notes
    -----
    For the Hamiltonian H = detuning * sigma_z / 2, using hbar = 1,
    the accumulated phase is detuning * duration.
    """
    if not np.isfinite(detuning) or not np.isfinite(duration):
        raise ValueError("detuning and duration must be finite")
    if duration < 0:
        raise ValueError("duration must be non-negative")

    return detuning * duration


def free_evolution_state(initial_state, detuning, duration):
    """Evolve a qubit ket under constant detuning.

    Parameters
    ----------
    initial_state : qutip.Qobj
        Normalized single-qubit ket. Normalization is assumed, not checked.
    detuning : float
        Finite angular-frequency offset in radians per second.
    duration : float
        Finite, non-negative evolution time in seconds.

    Returns
    -------
    qutip.Qobj
        Final ket in the rotating frame. The input state is not modified.

    Raises
    ------
    ValueError
        If detuning or duration is non-finite, or duration is negative.

    Notes
    -----
    Applies exp(-1j * detuning * duration * sigma_z / 2), using hbar = 1.
    """
    phase = free_evolution_phase(detuning, duration)
    propagator = (-0.5j * phase * qt.sigmaz()).expm()

    return propagator * initial_state


def evolve_with_pulses(initial_state, detuning, duration, pulse_times):
    """Evolve a qubit under constant detuning and ideal X pulses.

    Parameters
    ----------
    initial_state : qutip.Qobj
        Normalized single-qubit ket. Normalization is assumed, not checked.
    detuning : float
        Finite angular-frequency offset in radians per second.
    duration : float
        Finite, non-negative total evolution time in seconds.
    pulse_times : iterable of float
        Strictly increasing pulse times in seconds, inside (0, duration).
        An empty sequence gives free evolution.

    Returns
    -------
    qutip.Qobj
        Final ket in the rotating frame. The input state is not modified.

    Raises
    ------
    ValueError
        If detuning or duration is non-finite, duration is negative,
        or the pulse schedule is invalid.

    Notes
    -----
    Evolution is split at pulse times. Each instantaneous pulse applies
    sigma_x; the global phase of a physical pi rotation is omitted.
    """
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
    """Evolve a qubit under piecewise-constant detuning and ideal X pulses.

    Parameters
    ----------
    initial_state : qutip.Qobj
        Normalized single-qubit ket. Normalization is assumed, not checked.
    time_edges : array_like
        Finite one-dimensional interval boundaries in seconds. Must start
        at zero and strictly increase, with at least two boundaries.
    detunings : array_like
        Finite one-dimensional detunings in radians per second.
        Must contain one value per interval.
    pulse_times : array_like, optional
        Finite, strictly increasing pulse times inside the full evolution
        interval. Default is an empty sequence, meaning no pulses.

    Returns
    -------
    qutip.Qobj
        Final ket in the rotating frame. The input state is not modified.

    Raises
    ------
    ValueError
        If interval boundaries, detunings, or pulse times are invalid.

    Notes
    -----
    Intervals are split at every detuning change and pulse. Pulses are
    not rounded to the noise grid. A pulse at a detuning boundary is
    applied after the preceding interval and before the following one.
    """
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

    for start, end in pairwise(events):
        interval = np.searchsorted(time_edges, start, side="right") - 1
        state = free_evolution_state(state, detunings[interval], end - start)

        if np.any(pulse_times == end):
            state = qt.sigmax() * state

    return state
