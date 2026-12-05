"""Generate ideal Uhrig dynamical decoupling pulse timings."""

import numpy as np


def udd_pulse_times(duration, pulse_count):
    """Return Uhrig pulse times for a specified duration and pulse count.

    Parameters
    ----------
    duration : float
        Finite, positive total evolution time in seconds.
    pulse_count : int
        Positive number of pulses. Must be a Python integer;
        booleans are not accepted.

    Returns
    -------
    numpy.ndarray
        One-dimensional array of pulse_count pulse times in seconds,
        ordered from earliest to latest.

    Raises
    ------
    TypeError
        If pulse_count is not a Python integer or is a boolean.
    ValueError
        If duration is non-finite or non-positive, or pulse_count
        is non-positive.

    Notes
    -----
    Pulse j occurs at duration * sin(j*pi / (2*(pulse_count + 1)))**2,
    for j = 1, ..., pulse_count. A single pulse occurs at the midpoint,
    matching Hahn echo timing.

    This function specifies timing only. The evolution functions apply
    ideal instantaneous X pulses. Performance depends on the noise;
    UDD is not assumed to outperform CPMG in every regime.
    """
    if not np.isfinite(duration):
        raise ValueError("duration must be finite")
    if duration <= 0:
        raise ValueError("duration must be positive")
    if isinstance(pulse_count, bool) or not isinstance(pulse_count, int):
        raise TypeError("pulse_count must be an integer")
    if pulse_count < 1:
        raise ValueError("pulse_count must be positive")

    indices = np.arange(1, pulse_count + 1)
    angles = indices * np.pi / (2 * (pulse_count + 1))
    return duration * np.sin(angles) ** 2
