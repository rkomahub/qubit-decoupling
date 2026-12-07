import subprocess
import sys
from pathlib import Path

script = Path(__file__).resolve().parents[1] / "examples" / "plot_coherence.py"


def test_plot_cli_reports_missing_results(tmp_path):
    """Report a helpful CLI error when simulation results are missing.

    GIVEN: A directory without saved simulation results.
    WHEN: The plotting script is run for that directory.
    THEN: It exits unsuccessfully with guidance and without a traceback.
    """
    result = subprocess.run(
        [sys.executable, str(script), str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "run the comparison first" in result.stderr.lower()
    assert "Traceback" not in result.stderr


def test_plot_cli_preserves_existing_plot(tmp_path):
    """Protect an existing plot unless replacement is requested.

    GIVEN: A results directory containing an existing plot.
    WHEN: Plotting is requested without --overwrite.
    THEN: The command fails and the existing file remains unchanged.
    """
    output = tmp_path / "coherence.png"
    output.write_bytes(b"existing plot")

    result = subprocess.run(
        [sys.executable, str(script), str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "--overwrite" in result.stderr
    assert output.read_bytes() == b"existing plot"
