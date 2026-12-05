"""Generate stationary Ornstein-Uhlenbeck detuning trajectories."""

import numpy as np


def ou_noise(sample_count, time_step, strength, correlation_time, rng):
    """Generate a stationary, zero-mean Ornstein-Uhlenbeck trajectory.

    Parameters
    ----------
    sample_count : int
        Positive number of samples. Booleans are not accepted.
    time_step : float
        Finite, positive sampling interval in seconds.
    strength : float
        Finite, non-negative stationary standard deviation in rad/s.
    correlation_time : float
        Finite, positive correlation time in seconds.
    rng : numpy.random.Generator
        Random generator supplied by the caller. Its state advances
        during sampling; no global random state is changed.

    Returns
    -------
    numpy.ndarray
        One-dimensional array of sample_count detunings in rad/s.
        Holding each value for time_step seconds represents a total
        duration of sample_count * time_step.

    Raises
    ------
    TypeError
        If sample_count is not a Python integer or is a boolean.
    ValueError
        If sample_count is non-positive, a numerical noise parameter
        is non-finite, or its value is outside the allowed range.

    Notes
    -----
    The initial sample is drawn from the stationary Gaussian distribution.
    Subsequent samples use the exact OU transition distribution.
    Holding samples constant between grid points approximates continuous
    noise evolution.

    Reinitializing generators with the same seed reproduces the trajectory
    in the same software environment. Reusing one generator produces new
    trajectories on successive calls.

    Examples
    --------
    >>> rng = np.random.default_rng(42)
    >>> noise = ou_noise(10, 0.01, 2.0, 0.5, rng)
    >>> noise.shape
    (10,)
    """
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
