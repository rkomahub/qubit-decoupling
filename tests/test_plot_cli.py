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
