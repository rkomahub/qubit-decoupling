"""Generate ideal Carr-Purcell-Meiboom-Gill pulse timings."""

import numpy as np


def cpmg_pulse_times(duration, pulse_count):
    """Return CPMG pulse times for a specified duration and pulse count.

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
    Pulse j occurs at duration * (j - 0.5) / pulse_count,
    for j = 1, ..., pulse_count. The initial and final delays
    are half the spacing between successive pulses.

    This function specifies timing only. The evolution functions use
    ideal instantaneous X pulses under pure dephasing; pulse-error
    robustness associated with CPMG rotation phases is not modeled.
    """
    if not np.isfinite(duration):
        raise ValueError("duration must be finite")
    if duration <= 0:
        raise ValueError("duration must be positive")
    if isinstance(pulse_count, bool) or not isinstance(pulse_count, int):
        raise TypeError("pulse_count must be an integer")
    if pulse_count < 1:
        raise ValueError("pulse_count must be positive")

    return duration * (np.arange(pulse_count) + 0.5) / pulse_count
