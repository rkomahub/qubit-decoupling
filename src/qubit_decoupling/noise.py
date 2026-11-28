import numpy as np


def ou_noise(sample_count, time_step, strength, correlation_time, rng):
    """Return stationary Ornstein-Uhlenbeck detunings in rad/s, sampled every time_step seconds."""
    if isinstance(sample_count, bool) or not isinstance(sample_count, int):
        raise TypeError("sample_count must be an integer")
    if sample_count < 1:
        raise ValueError("sample_count must be positive")

    parameters = [time_step, strength, correlation_time]
    if not np.all(np.isfinite(parameters)):
        raise ValueError("noise parameters must be finite")
    if time_step <= 0 or correlation_time <= 0 or strength < 0:
        raise ValueError(
            "time_step and correlation_time must be positive; "
            "strength must be non-negative"
        )

    decay = np.exp(-time_step / correlation_time)
    fluctuation = strength * np.sqrt(-np.expm1(-2 * time_step / correlation_time))

    noise = np.empty(sample_count)
    noise[0] = rng.normal(scale=strength)

    for index in range(1, sample_count):
        noise[index] = decay * noise[index - 1] + rng.normal(scale=fluctuation)

    return noise
