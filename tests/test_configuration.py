import json
import runpy
from pathlib import Path

import pytest

script = Path(__file__).resolve().parents[1] / "examples" / "compare_protocols.py"
load_settings = runpy.run_path(str(script))["load_settings"]


@pytest.mark.parametrize("time_step", [0.0, -0.01])
def test_configuration_rejects_non_positive_time_step(tmp_path, time_step):
    """Check that invalid time steps are rejected before simulation."""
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
    """Check that the requested timeline cannot run backwards."""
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
    """Check that durations must be numbers rather than numeric strings."""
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
