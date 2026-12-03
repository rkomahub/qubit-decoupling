import numpy as np
import pytest

from qubit_decoupling.sequences.cpmg import cpmg_pulse_times
from qubit_decoupling.sequences.hahn import hahn_pulse_times


def test_cpmg_two_pulses_have_expected_times():
    """Check independently calculated pulse positions over two seconds."""
    pulse_times = cpmg_pulse_times(duration=2.0, pulse_count=2)

    np.testing.assert_allclose(pulse_times, [0.5, 1.5])


def test_cpmg_one_pulse_matches_hahn():
    """Check that single-pulse CPMG reduces to Hahn echo timing."""
    pulse_times = cpmg_pulse_times(duration=2.0, pulse_count=1)

    np.testing.assert_allclose(pulse_times, hahn_pulse_times(duration=2.0))


@pytest.mark.parametrize("pulse_count", [0, -1])
def test_cpmg_rejects_non_positive_pulse_count(pulse_count):
    """Check that CPMG requires at least one pulse."""
    with pytest.raises(ValueError, match="pulse_count must be positive"):
        cpmg_pulse_times(duration=2.0, pulse_count=pulse_count)


@pytest.mark.parametrize("pulse_count", [1.5, "2", True])
def test_cpmg_rejects_non_integer_pulse_count(pulse_count):
    """Check that pulse counts are integers rather than fractions or flags."""
    with pytest.raises(TypeError, match="pulse_count must be an integer"):
        cpmg_pulse_times(duration=2.0, pulse_count=pulse_count)


@pytest.mark.parametrize("duration", [0.0, -1.0])
def test_cpmg_rejects_non_positive_duration(duration):
    """Check that a CPMG sequence requires a positive duration."""
    with pytest.raises(ValueError, match="duration must be positive"):
        cpmg_pulse_times(duration=duration, pulse_count=2)


@pytest.mark.parametrize("duration", [np.nan, np.inf, -np.inf])
def test_cpmg_rejects_non_finite_duration(duration):
    """Check that undefined or infinite durations cannot produce pulse times."""
    with pytest.raises(ValueError, match="duration must be finite"):
        cpmg_pulse_times(duration=duration, pulse_count=2)
