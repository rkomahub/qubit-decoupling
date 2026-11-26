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
        state = free_evolution_state(
            state, detuning, pulse_time - previous_time
        )
        state = qt.sigmax() * state
        previous_time = pulse_time

    return free_evolution_state(state, detuning, duration - previous_time)