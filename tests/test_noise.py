import numpy as np

from qubit_decoupling.noise import ou_noise


def test_ou_noise_is_zero_when_strength_is_zero():
    """Check that zero noise strength produces no detuning."""
    noise = ou_noise(
        sample_count=10,
        time_step=0.01,
        strength=0.0,
        correlation_time=0.5,
        rng=np.random.default_rng(42),
    )

    np.testing.assert_array_equal(noise, np.zeros(10))


def test_ou_noise_is_reproducible_with_same_seed():
    """Check that identical seeds and parameters produce identical noise."""
    parameters = {
        "sample_count": 20,
        "time_step": 0.01,
        "strength": 2.0,
        "correlation_time": 0.5,
    }

    first = ou_noise(**parameters, rng=np.random.default_rng(42))
    second = ou_noise(**parameters, rng=np.random.default_rng(42))

    np.testing.assert_array_equal(first, second)
