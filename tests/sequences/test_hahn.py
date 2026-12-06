import numpy as np
import pytest

from qubit_decoupling.sequences.hahn import hahn_pulse_times


def test_hahn_pulse_is_at_midpoint():
    """Check that Hahn echo places one pulse at the midpoint.

    GIVEN: A total evolution duration of two seconds.
    WHEN: Hahn pulse times are generated.
    THEN: The returned array contains exactly one pulse at one second.
    """
    pulse_times = hahn_pulse_times(duration=2.0)

    np.testing.assert_allclose(pulse_times, [1.0])


@pytest.mark.parametrize("duration", [0.0, -1.0])
def test_hahn_rejects_non_positive_duration(duration):
    """Check that non-positive durations are rejected.

    GIVEN: A zero or negative evolution duration.
    WHEN: Hahn pulse times are requested.
    THEN: ValueError is raised with guidance that duration must be positive.
    """
    with pytest.raises(ValueError, match="duration must be positive"):
        hahn_pulse_times(duration)


@pytest.mark.parametrize("duration", [np.nan, np.inf, -np.inf])
def test_hahn_rejects_non_finite_duration(duration):
    """Check that undefined or infinite durations are rejected.

    GIVEN: A duration equal to NaN, positive infinity, or negative infinity.
    WHEN: Hahn pulse times are requested.
    THEN: ValueError is raised with guidance that duration must be finite.
    """
    with pytest.raises(ValueError, match="duration must be finite"):
        hahn_pulse_times(duration)
