import numpy as np


def cpmg_pulse_times(duration, pulse_count):
    """Return CPMG pulse times in seconds for a positive duration."""
    if not np.isfinite(duration):
        raise ValueError("duration must be finite")
    if duration <= 0:
        raise ValueError("duration must be positive")
    if isinstance(pulse_count, bool) or not isinstance(pulse_count, int):
        raise TypeError("pulse_count must be an integer")
    if pulse_count < 1:
        raise ValueError("pulse_count must be positive")

    return duration * (np.arange(pulse_count) + 0.5) / pulse_count
