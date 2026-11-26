import numpy as np
import pytest
import qutip as qt

from qubit_decoupling.evolution import (
    evolve_with_pulses,
    free_evolution_phase,
    free_evolution_state,
)
from qubit_decoupling.sequences.hahn import hahn_pulse_times


def test_free_evolution_phase_matches_constant_detuning():
    """Check the phase against an independently calculated constant-detuning result."""
    phase = free_evolution_phase(detuning=2.0, duration=0.5)

    assert phase == pytest.approx(1.0)


def test_free_evolution_phase_is_zero_at_zero_duration():
    """Check that no phase accumulates when no time elapses."""
    phase = free_evolution_phase(detuning=2.0, duration=0.0)

    assert phase == pytest.approx(0.0)


def test_free_evolution_phase_allows_negative_detuning():
    """Check that negative detuning reverses the accumulated phase."""
    phase = free_evolution_phase(detuning=-2.0, duration=0.5)

    assert phase == pytest.approx(-1.0)


def test_free_evolution_phase_rejects_negative_duration():
    """Check that a negative evolution duration is rejected."""
    with pytest.raises(ValueError, match="duration must be non-negative"):
        free_evolution_phase(detuning=2.0, duration=-0.5)


def test_free_evolution_state_matches_analytical_solution():
    """Check state evolution against independently calculated amplitudes."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = free_evolution_state(initial_state, detuning=2.0, duration=0.5)
    expected = np.array(
        [
            [np.exp(-0.5j) / np.sqrt(2)],
            [np.exp(0.5j) / np.sqrt(2)],
        ]
    )

    np.testing.assert_allclose(final_state.full(), expected)


def test_free_evolution_state_is_unchanged_at_zero_duration():
    """Check that no evolution occurs when no time elapses."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = free_evolution_state(initial_state, detuning=2.0, duration=0.0)

    np.testing.assert_allclose(final_state.full(), initial_state.full())


def test_hahn_echo_refocuses_constant_detuning():
    """Check that a midpoint X pulse restores the initial plus state."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = evolve_with_pulses(
        initial_state,
        detuning=2.0,
        duration=1.0,
        pulse_times=hahn_pulse_times(1.0),
    )

    assert abs(initial_state.overlap(final_state)) ** 2 == pytest.approx(1.0)


def test_evolution_without_pulses_matches_free_evolution():
    """Check that an empty pulse sequence gives free evolution."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = evolve_with_pulses(
        initial_state, detuning=2.0, duration=1.0, pulse_times=[]
    )
    expected = free_evolution_state(initial_state, detuning=2.0, duration=1.0)

    np.testing.assert_allclose(final_state.full(), expected.full())


@pytest.mark.parametrize(
    "pulse_times",
    [
        [-0.1],
        [0.0],
        [1.0],
        [1.1],
        [0.5, 0.5],
        [0.7, 0.3],
    ],
)
def test_evolution_rejects_invalid_pulse_times(pulse_times):
    """Check that pulses are strictly ordered and inside the evolution interval."""
    initial_state = qt.basis(2, 0)

    with pytest.raises(
        ValueError, match="pulse times must be increasing and inside duration"
    ):
        evolve_with_pulses(
            initial_state, detuning=2.0, duration=1.0, pulse_times=pulse_times
        )


def test_evolution_with_pulses_rejects_negative_duration():
    """Check that a negative evolution duration is rejected."""
    with pytest.raises(ValueError, match="duration must be non-negative"):
        evolve_with_pulses(qt.basis(2, 0), detuning=2.0, duration=-1.0, pulse_times=[])
