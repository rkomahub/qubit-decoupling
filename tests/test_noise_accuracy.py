import numpy as np
import pytest

from qubit_decoupling.noise import ou_noise


def test_ou_free_evolution_matches_analytical_coherence():
    """Check sampled OU coherence against an analytical prediction.

    GIVEN: Stationary OU noise with a fixed seed, 5000 realizations,
        and a one-second duration divided into 200 intervals.
    WHEN: Free-evolution phase factors are calculated and averaged.
    THEN: The complex average differs from the continuous OU prediction
        by no more than an absolute tolerance of 0.04.

    The tolerance allows finite-ensemble fluctuations and discretization
    error. This test checks noise sampling and phase averaging, not
    the QuTiP propagator.
    """
    duration = 1.0
    strength = 2.0
    correlation_time = 0.2
    interval_count = 200
    realization_count = 5000
    time_step = duration / interval_count
    rng = np.random.default_rng(42)

    phase_factors = np.empty(realization_count, dtype=complex)

    for index in range(realization_count):
        detunings = ou_noise(interval_count, time_step, strength, correlation_time, rng)
        phase = time_step * np.sum(detunings)
        phase_factors[index] = np.exp(-1j * phase)

    expected = np.exp(
        -(strength**2)
        * (
            correlation_time * duration
            - correlation_time**2 * (-np.expm1(-duration / correlation_time))
        )
    )

    assert np.mean(phase_factors) == pytest.approx(expected, abs=0.04)


def test_discrete_ou_coherence_approaches_continuous_limit():
    """Check free-evolution coherence convergence under noise-grid refinement.

    GIVEN: Stationary OU noise with fixed duration, strength, and correlation time.
    WHEN: The exact discrete phase variance is evaluated using 20 and 200 intervals.
    THEN: The finer-grid coherence error is below 1e-4 and less than one-fiftieth
        of the coarse-grid error.

    This checks the discretization formula, not the simulator implementation.
    """
    duration = 1.0
    strength = 2.0
    correlation_time = 0.2

    continuous = np.exp(
        -(strength**2)
        * (
            correlation_time * duration
            - correlation_time**2 * (-np.expm1(-duration / correlation_time))
        )
    )

    errors = []

    for interval_count in (20, 200):
        time_step = duration / interval_count
        lags = np.arange(1, interval_count)

        phase_variance = (
            strength**2
            * time_step**2
            * (
                interval_count
                + 2
                * np.sum(
                    (interval_count - lags)
                    * np.exp(-lags * time_step / correlation_time)
                )
            )
        )
        discrete_coherence = np.exp(-phase_variance / 2)
        errors.append(abs(discrete_coherence - continuous))

    assert errors[1] < errors[0] / 50
    assert errors[1] < 1e-4
