import numpy as np
import pytest
import qutip as qt

from qubit_decoupling.evolution import (
    evolve_with_pulses,
    free_evolution_phase,
    free_evolution_state,
    piecewise_evolution_state,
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


def test_piecewise_evolution_cancels_opposite_phases():
    """Check that intervals with opposite accumulated phases cancel."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = piecewise_evolution_state(
        initial_state,
        time_edges=[0.0, 0.5, 1.5],
        detunings=[2.0, -1.0],
    )

    np.testing.assert_allclose(final_state.full(), initial_state.full(), atol=1e-12)


def test_piecewise_evolution_matches_nonzero_analytical_phase():
    """Check that interval phases accumulate to the expected nonzero value."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = piecewise_evolution_state(
        initial_state,
        time_edges=[0.0, 0.5, 1.5],
        detunings=[2.0, 1.0],
    )
    expected = np.array(
        [
            [np.exp(-1j) / np.sqrt(2)],
            [np.exp(1j) / np.sqrt(2)],
        ]
    )

    np.testing.assert_allclose(final_state.full(), expected, atol=1e-12)


@pytest.mark.parametrize(
    "time_edges, detunings",
    [
        ([0.0, 1.0], []),
        ([0.0, 0.5, 1.0], [2.0]),
        ([0.0, 1.0], [2.0, 3.0]),
    ],
)
def test_piecewise_evolution_rejects_mismatched_intervals(time_edges, detunings):
    """Check that each time interval requires exactly one detuning."""
    with pytest.raises(ValueError, match="provide one detuning per time interval"):
        piecewise_evolution_state(qt.basis(2, 0), time_edges, detunings)


@pytest.mark.parametrize(
    "time_edges",
    [
        [0.1, 0.5, 1.0],
        [0.0, 0.5, 0.5],
        [0.0, 0.7, 0.3],
        [0.0, -0.5, 1.0],
    ],
)
def test_piecewise_evolution_rejects_invalid_time_edges(time_edges):
    """Check that time intervals form an ordered timeline starting at zero."""
    with pytest.raises(
        ValueError, match="time_edges must start at zero and strictly increase"
    ):
        piecewise_evolution_state(qt.basis(2, 0), time_edges, detunings=[2.0, 1.0])


@pytest.mark.parametrize(
    "time_edges, detunings",
    [
        ([0.0, np.nan], [2.0]),
        ([0.0, np.inf], [2.0]),
        ([0.0, 1.0], [np.nan]),
        ([0.0, 1.0], [np.inf]),
    ],
)
def test_piecewise_evolution_rejects_non_finite_values(time_edges, detunings):
    """Check that undefined or infinite values cannot enter the evolution."""
    with pytest.raises(ValueError, match="times and detunings must be finite"):
        piecewise_evolution_state(qt.basis(2, 0), time_edges, detunings)


@pytest.mark.parametrize(
    "time_edges, detunings",
    [
        ([[0.0, 1.0]], [2.0]),
        ([0.0, 1.0], [[2.0]]),
    ],
)
def test_piecewise_evolution_rejects_multidimensional_inputs(time_edges, detunings):
    """Check that inputs describe a single timeline and detuning sequence."""
    with pytest.raises(ValueError, match="must be one-dimensional"):
        piecewise_evolution_state(qt.basis(2, 0), time_edges, detunings)


def test_piecewise_evolution_handles_pulse_inside_noise_interval():
    """Check a pulse that occurs between noise-change times."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = piecewise_evolution_state(
        initial_state,
        time_edges=[0.0, 0.5, 1.0],
        detunings=[2.0, 4.0],
        pulse_times=[0.75],
    )
    expected = np.array(
        [
            [np.exp(0.5j) / np.sqrt(2)],
            [np.exp(-0.5j) / np.sqrt(2)],
        ]
    )

    np.testing.assert_allclose(final_state.full(), expected, atol=1e-12)


def test_piecewise_evolution_handles_pulse_at_noise_boundary():
    """Check that a pulse at a noise boundary is applied exactly once."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = piecewise_evolution_state(
        initial_state,
        time_edges=[0.0, 0.5, 1.0],
        detunings=[2.0, 4.0],
        pulse_times=[0.5],
    )
    expected = np.array(
        [
            [np.exp(-0.5j) / np.sqrt(2)],
            [np.exp(0.5j) / np.sqrt(2)],
        ]
    )

    np.testing.assert_allclose(final_state.full(), expected, atol=1e-12)


@pytest.mark.parametrize(
    "detuning, duration",
    [
        (2.0, np.nan),
        (2.0, np.inf),
        (2.0, -np.inf),
        (np.nan, 1.0),
        (np.inf, 1.0),
        (-np.inf, 1.0),
    ],
)
def test_free_evolution_phase_rejects_non_finite_inputs(detuning, duration):
    """Check that undefined or infinite inputs cannot produce a phase."""
    with pytest.raises(ValueError, match="detuning and duration must be finite"):
        free_evolution_phase(detuning, duration)
