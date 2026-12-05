"""Generate pulse timings for ideal Hahn echo."""

import numpy as np


def hahn_pulse_times(duration):
    """Return the midpoint pulse time for a Hahn echo sequence.

    Parameters
    ----------
    duration : float
        Finite, positive total evolution time in seconds.

    Returns
    -------
    numpy.ndarray
        One-dimensional array containing the single pulse time,
        duration / 2, in seconds.

    Raises
    ------
    ValueError
        If duration is non-finite or non-positive.

    Notes
    -----
    This function specifies timing only. The evolution functions apply
    an ideal instantaneous X pulse at the returned time.
    """
    if not np.isfinite(duration):
        raise ValueError("duration must be finite")
    if duration <= 0:
        raise ValueError("duration must be positive")

    return np.array([duration / 2])
