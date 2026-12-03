import numpy as np
import pytest

from qubit_decoupling.noise import ou_noise


def test_ou_free_evolution_matches_analytical_coherence():
    """Check sampled OU phases against the continuous-noise prediction."""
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
