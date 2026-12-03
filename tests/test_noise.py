import numpy as np
import pytest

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


@pytest.mark.parametrize(
    "parameter, value, exception",
    [
        ("sample_count", 1.5, TypeError),
        ("sample_count", True, TypeError),
        ("sample_count", 0, ValueError),
        ("sample_count", -1, ValueError),
        ("time_step", 0.0, ValueError),
        ("time_step", -0.01, ValueError),
        ("correlation_time", 0.0, ValueError),
        ("correlation_time", -0.5, ValueError),
        ("strength", -1.0, ValueError),
        ("time_step", np.nan, ValueError),
        ("correlation_time", np.inf, ValueError),
        ("strength", -np.inf, ValueError),
    ],
)
def test_ou_noise_rejects_invalid_parameters(parameter, value, exception):
    """Check that invalid parameters are rejected before generating noise."""
    parameters = {
        "sample_count": 10,
        "time_step": 0.01,
        "strength": 2.0,
        "correlation_time": 0.5,
    }
    parameters[parameter] = value

    with pytest.raises(exception):
        ou_noise(**parameters, rng=np.random.default_rng(42))
