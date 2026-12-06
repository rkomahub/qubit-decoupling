import json
import runpy
from pathlib import Path

import pytest

script = Path(__file__).resolve().parents[1] / "examples" / "compare_protocols.py"
load_settings = runpy.run_path(str(script))["load_settings"]


@pytest.mark.parametrize("time_step", [0.0, -0.01])
def test_configuration_rejects_non_positive_time_step(tmp_path, time_step):
    """Check that configuration rejects non-positive time steps.

    GIVEN: An otherwise valid JSON configuration with a zero or
        negative time step.
    WHEN: The configuration is loaded and validated.
    THEN: ValueError identifies time_step_s as invalid.
    """
    settings = {
        "seed": 42,
        "realization_count": 10,
        "pulse_count": 4,
        "strength_rad_s": 2.0,
        "correlation_time_s": 0.2,
        "time_step_s": time_step,
        "durations_s": [0.0, 1.0],
    }
    config = tmp_path / "config.json"
    config.write_text(json.dumps(settings), encoding="utf-8")

    with pytest.raises(ValueError, match="time_step_s"):
        load_settings(config)


def test_configuration_rejects_unordered_durations(tmp_path):
    """Check that configuration rejects a timeline that runs backwards.

    GIVEN: An otherwise valid JSON configuration with durations
        ordered as 0.0, 1.0, and 0.5 seconds.
    WHEN: The configuration is loaded and validated.
    THEN: ValueError identifies durations_s as invalid.
    """
    settings = {
        "seed": 42,
        "realization_count": 10,
        "pulse_count": 4,
        "strength_rad_s": 2.0,
        "correlation_time_s": 0.2,
        "time_step_s": 0.01,
        "durations_s": [0.0, 1.0, 0.5],
    }
    config = tmp_path / "config.json"
    config.write_text(json.dumps(settings), encoding="utf-8")

    with pytest.raises(ValueError, match="durations_s"):
        load_settings(config)


def test_configuration_rejects_string_durations(tmp_path):
    """Check that durations must be numbers rather than numeric strings.

    GIVEN: An otherwise valid JSON configuration containing
        the strings "0.1" and "0.2" as durations.
    WHEN: The configuration is loaded and validated.
    THEN: TypeError states that durations_s must contain numbers.
    """
    settings = {
        "seed": 42,
        "realization_count": 10,
        "pulse_count": 4,
        "strength_rad_s": 2.0,
        "correlation_time_s": 0.2,
        "time_step_s": 0.01,
        "durations_s": ["0.1", "0.2"],
    }
    config = tmp_path / "config.json"
    config.write_text(json.dumps(settings), encoding="utf-8")

    with pytest.raises(TypeError, match="durations_s must contain numbers"):
        load_settings(config)
