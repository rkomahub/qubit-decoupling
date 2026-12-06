import json
import runpy
import subprocess
import sys
from pathlib import Path

import numpy as np

script = Path(__file__).resolve().parents[1] / "examples" / "compare_protocols.py"
compare_at_duration = runpy.run_path(str(script))["compare_at_duration"]


def test_comparison_preserves_coherence_without_noise():
    """Check that every protocol preserves coherence without noise.

    GIVEN: An initial plus state, zero noise strength, two realizations,
        and four pulses for CPMG and UDD.
    WHEN: All four protocols are compared over one second.
    THEN: Every coherence magnitude equals one within 1e-12.
    """
    settings = {
        "realization_count": 2,
        "pulse_count": 4,
        "strength_rad_s": 0.0,
        "correlation_time_s": 0.2,
    }

    coherences = compare_at_duration(
        duration=1.0,
        interval_count=4,
        rng=np.random.default_rng(42),
        settings=settings,
    )

    np.testing.assert_allclose(coherences, [1.0, 1.0, 1.0, 1.0], rtol=0, atol=1e-12)


def test_comparison_cli_saves_results_in_selected_directory(tmp_path):
    """Check that the CLI saves consistent results in the requested directory.

    GIVEN: A temporary zero-noise configuration requesting durations
        of zero and 0.1 seconds.
    WHEN: The comparison CLI runs from a temporary working directory
        with a nested relative output path.
    THEN: It exits successfully and saves CSV and JSON files containing
        the expected columns, times, unit coherences, and input settings.
    """
    settings = {
        "seed": 42,
        "realization_count": 2,
        "pulse_count": 2,
        "strength_rad_s": 0.0,
        "correlation_time_s": 0.2,
        "time_step_s": 0.05,
        "durations_s": [0.0, 0.1],
    }
    config = tmp_path / "config.json"
    config.write_text(json.dumps(settings), encoding="utf-8")

    subprocess.run(
        [
            sys.executable,
            str(script),
            "--config",
            str(config),
            "--output",
            "runs/check",
        ],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )

    output_dir = tmp_path / "runs" / "check"
    data = np.genfromtxt(output_dir / "coherence.csv", delimiter=",", names=True)
    saved_settings = json.loads(
        (output_dir / "settings.json").read_text(encoding="utf-8")
    )

    assert data.dtype.names == ("time_s", "free", "hahn", "cpmg", "udd")
    np.testing.assert_allclose(data["time_s"], settings["durations_s"])

    for protocol in ("free", "hahn", "cpmg", "udd"):
        np.testing.assert_allclose(data[protocol], 1.0, rtol=0, atol=1e-12)

    assert {key: saved_settings[key] for key in settings} == settings
