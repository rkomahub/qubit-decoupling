import runpy
from pathlib import Path

import numpy as np

script = Path(__file__).resolve().parents[1] / "examples" / "compare_protocols.py"
compare_at_duration = runpy.run_path(str(script))["compare_at_duration"]


def test_comparison_preserves_coherence_without_noise():
    """Check that the full comparison preserves coherence when noise is absent."""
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
