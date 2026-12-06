import numpy as np
import pytest

from qubit_decoupling.sequences.hahn import hahn_pulse_times
from qubit_decoupling.sequences.udd import udd_pulse_times


def test_udd_three_pulses_have_expected_times():
    """Check UDD timing against independently simplified positions.

    GIVEN: Three pulses over a total duration of four seconds.
    WHEN: UDD pulse times are generated.
    THEN: They occur at 2-sqrt(2), 2, and 2+sqrt(2) seconds.
    """
    pulse_times = udd_pulse_times(duration=4.0, pulse_count=3)
    expected = [2 - np.sqrt(2), 2.0, 2 + np.sqrt(2)]

    np.testing.assert_allclose(pulse_times, expected)


def test_udd_one_pulse_matches_hahn():
    """Check that single-pulse UDD matches Hahn echo timing.

    GIVEN: A two-second duration and one UDD pulse.
    WHEN: UDD and Hahn pulse times are generated.
    THEN: Their pulse times agree within numerical tolerance.
    """
    pulse_times = udd_pulse_times(duration=2.0, pulse_count=1)

    np.testing.assert_allclose(pulse_times, hahn_pulse_times(duration=2.0))


@pytest.mark.parametrize("pulse_count", [0, -1])
def test_udd_rejects_non_positive_pulse_count(pulse_count):
    """Check that non-positive pulse counts are rejected.

    GIVEN: A valid duration and a zero or negative pulse count.
    WHEN: UDD pulse times are requested.
    THEN: ValueError states that pulse_count must be positive.
    """
    with pytest.raises(ValueError, match="pulse_count must be positive"):
        udd_pulse_times(duration=2.0, pulse_count=pulse_count)


@pytest.mark.parametrize("pulse_count", [1.5, "2", True])
def test_udd_rejects_non_integer_pulse_count(pulse_count):
    """Check that invalid pulse-count types are rejected.

    GIVEN: A fractional, string, or boolean pulse count.
    WHEN: UDD pulse times are requested.
    THEN: TypeError states that pulse_count must be an integer.
    """
    with pytest.raises(TypeError, match="pulse_count must be an integer"):
        udd_pulse_times(duration=2.0, pulse_count=pulse_count)


@pytest.mark.parametrize("duration", [0.0, -1.0])
def test_udd_rejects_non_positive_duration(duration):
    """Check that non-positive durations are rejected.

    GIVEN: Two pulses and a zero or negative duration.
    WHEN: UDD pulse times are requested.
    THEN: ValueError states that duration must be positive.
    """
    with pytest.raises(ValueError, match="duration must be positive"):
        udd_pulse_times(duration=duration, pulse_count=2)


@pytest.mark.parametrize("duration", [np.nan, np.inf, -np.inf])
def test_udd_rejects_non_finite_duration(duration):
    """Check that undefined or infinite durations are rejected.

    GIVEN: Two pulses and a duration of NaN or either infinity.
    WHEN: UDD pulse times are requested.
    THEN: ValueError states that duration must be finite.
    """
    with pytest.raises(ValueError, match="duration must be finite"):
        udd_pulse_times(duration=duration, pulse_count=2)
