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
    """Check phase accumulation against an independent analytical result.

    GIVEN: Detuning of 2 rad/s and duration of 0.5 seconds.
    WHEN: The accumulated phase is calculated.
    THEN: The result is approximately 1 radian.
    """
    phase = free_evolution_phase(detuning=2.0, duration=0.5)

    assert phase == pytest.approx(1.0)


def test_free_evolution_phase_is_zero_at_zero_duration():
    """Check that no phase accumulates without elapsed time.

    GIVEN: Detuning of 2 rad/s and zero duration.
    WHEN: The accumulated phase is calculated.
    THEN: The result is approximately zero.
    """
    phase = free_evolution_phase(detuning=2.0, duration=0.0)

    assert phase == pytest.approx(0.0)


def test_free_evolution_phase_allows_negative_detuning():
    """Check that negative detuning reverses phase accumulation.

    GIVEN: Detuning of -2 rad/s and duration of 0.5 seconds.
    WHEN: The accumulated phase is calculated.
    THEN: The result is approximately -1 radian.
    """
    phase = free_evolution_phase(detuning=-2.0, duration=0.5)

    assert phase == pytest.approx(-1.0)


def test_free_evolution_phase_rejects_negative_duration():
    """Check that negative evolution time is rejected.

    GIVEN: Detuning of 2 rad/s and duration of -0.5 seconds.
    WHEN: The accumulated phase is requested.
    THEN: ValueError states that duration must be non-negative.
    """
    with pytest.raises(ValueError, match="duration must be non-negative"):
        free_evolution_phase(detuning=2.0, duration=-0.5)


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
    """Check that non-finite inputs cannot produce a phase.

    GIVEN: Otherwise valid inputs with NaN or either infinity
        as the detuning or duration.
    WHEN: The accumulated phase is requested.
    THEN: ValueError states that detuning and duration must be finite.
    """
    with pytest.raises(ValueError, match="detuning and duration must be finite"):
        free_evolution_phase(detuning, duration)


def test_free_evolution_state_matches_analytical_solution():
    """Check state evolution against analytical amplitudes.

    GIVEN: A plus state, detuning of 2 rad/s, and duration of 0.5 seconds.
    WHEN: Free evolution is applied.
    THEN: The amplitudes match exp(-0.5i)/sqrt(2) and exp(0.5i)/sqrt(2).
    """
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
    """Check that zero duration leaves the state unchanged.

    GIVEN: A plus state, detuning of 2 rad/s, and zero duration.
    WHEN: Free evolution is applied.
    THEN: The final amplitudes match the initial amplitudes.
    """
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = free_evolution_state(initial_state, detuning=2.0, duration=0.0)

    np.testing.assert_allclose(final_state.full(), initial_state.full())


def test_hahn_echo_refocuses_constant_detuning():
    """Check Hahn refocusing of constant detuning.

    GIVEN: A plus state and constant detuning of 2 rad/s.
    WHEN: It evolves for one second with a midpoint X pulse.
    THEN: Its squared overlap with the initial state is approximately one.
    """
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = evolve_with_pulses(
        initial_state,
        detuning=2.0,
        duration=1.0,
        pulse_times=hahn_pulse_times(1.0),
    )

    assert abs(initial_state.overlap(final_state)) ** 2 == pytest.approx(1.0)


def test_evolution_without_pulses_matches_free_evolution():
    """Check that an empty pulse schedule gives free evolution.

    GIVEN: A plus state, constant detuning, and an empty pulse schedule.
    WHEN: Pulsed and free evolution are calculated for the same duration.
    THEN: Their final amplitudes agree within numerical tolerance.
    """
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
    """Check that invalid pulse schedules are rejected.

    GIVEN: Pulse times outside the open evolution interval,
        at its endpoints, duplicated, or incorrectly ordered.
    WHEN: Constant-detuning evolution with those pulses is requested.
    THEN: ValueError identifies the invalid pulse schedule.
    """
    initial_state = qt.basis(2, 0)

    with pytest.raises(
        ValueError, match="pulse times must be increasing and inside duration"
    ):
        evolve_with_pulses(
            initial_state, detuning=2.0, duration=1.0, pulse_times=pulse_times
        )


def test_evolution_with_pulses_rejects_negative_duration():
    """Check that pulsed evolution rejects negative duration.

    GIVEN: A valid qubit state, negative duration, and no pulses.
    WHEN: Pulsed evolution is requested.
    THEN: ValueError states that duration must be non-negative.
    """
    with pytest.raises(ValueError, match="duration must be non-negative"):
        evolve_with_pulses(qt.basis(2, 0), detuning=2.0, duration=-1.0, pulse_times=[])


def test_piecewise_evolution_cancels_opposite_phases():
    """Check cancellation of opposite accumulated phases.

    GIVEN: A plus state with detuning of 2 rad/s for 0.5 seconds,
        followed by -1 rad/s for one second.
    WHEN: Piecewise evolution is applied without pulses.
    THEN: The cancelling phases restore the initial amplitudes.
    """
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    final_state = piecewise_evolution_state(
        initial_state,
        time_edges=[0.0, 0.5, 1.5],
        detunings=[2.0, -1.0],
    )

    np.testing.assert_allclose(final_state.full(), initial_state.full(), atol=1e-12)


def test_piecewise_evolution_matches_nonzero_analytical_phase():
    """Check accumulation of a nonzero phase across intervals.

    GIVEN: A plus state with detuning of 2 rad/s for 0.5 seconds,
        followed by 1 rad/s for one second.
    WHEN: Piecewise evolution is applied without pulses.
    THEN: The final amplitudes match an analytical total phase of 2 radians.
    """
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
    """Check that every interval requires exactly one detuning.

    GIVEN: Time boundaries with too few or too many detuning values.
    WHEN: Piecewise evolution is requested.
    THEN: ValueError states that one detuning is required per interval.
    """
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
    """Check that time boundaries define a valid timeline.

    GIVEN: Boundaries that start away from zero, repeat,
        decrease, or include a negative time.
    WHEN: Piecewise evolution is requested.
    THEN: ValueError requires boundaries starting at zero and increasing.
    """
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
    """Check that non-finite times and detunings are rejected.

    GIVEN: Otherwise valid inputs with NaN or positive infinity
        in the time boundaries or detunings.
    WHEN: Piecewise evolution is requested.
    THEN: ValueError states that times and detunings must be finite.
    """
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
    """Check that the timeline and detunings are one-dimensional.

    GIVEN: A multidimensional array of time boundaries or detunings.
    WHEN: Piecewise evolution is requested.
    THEN: ValueError states that both inputs must be one-dimensional.
    """
    with pytest.raises(ValueError, match="must be one-dimensional"):
        piecewise_evolution_state(qt.basis(2, 0), time_edges, detunings)


def test_piecewise_evolution_handles_pulse_inside_noise_interval():
    """Check evolution when a pulse falls between detuning changes.

    GIVEN: A plus state with detunings of 2 and 4 rad/s,
        changing at 0.5 seconds.
    WHEN: Evolution runs to one second with an X pulse at 0.75 seconds.
    THEN: The final amplitudes match exp(0.5i)/sqrt(2)
        and exp(-0.5i)/sqrt(2).
    """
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
    """Check that a pulse at a detuning boundary is applied once.

    GIVEN: A plus state with detunings of 2 and 4 rad/s,
        changing at 0.5 seconds.
    WHEN: Evolution runs to one second with an X pulse at that boundary.
    THEN: The final amplitudes match exp(-0.5i)/sqrt(2)
        and exp(0.5i)/sqrt(2).
    """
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
