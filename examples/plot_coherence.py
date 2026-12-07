"""Plot coherence curves from previously saved simulation results."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main():
    """Plot previously saved coherence curves."""
    parser = argparse.ArgumentParser(
        description="Plot previously saved coherence results."
    )
    parser.add_argument(
        "results_dir",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "results",
        help="Directory containing coherence.csv and settings.json.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing coherence plot.",
    )
    args = parser.parse_args()
    results_dir = args.results_dir
    output = results_dir / "coherence.png"
    if output.exists() and not args.overwrite:
        parser.error(
            f"Plot already exists at '{output}'. "
            "Choose another directory or use --overwrite."
        )
    required_files = ("coherence.csv", "settings.json")
    missing_files = [
        name for name in required_files if not (results_dir / name).is_file()
    ]
    if missing_files:
        parser.error(
            f"Missing results in '{results_dir}': {', '.join(missing_files)}. "
            "Run the comparison first and pass its output directory."
        )
    try:
        settings = json.loads(
            (results_dir / "settings.json").read_text(encoding="utf-8")
        )
        pulse_count = settings["pulse_count"]
        data = np.genfromtxt(
            results_dir / "coherence.csv",
            delimiter=",",
            names=True,
        )
        required_columns = {"time_s", "free", "hahn", "cpmg", "udd"}
        if not required_columns.issubset(data.dtype.names or ()):
            raise ValueError("coherence.csv is missing required columns")
        if data.size == 0:
            raise ValueError("coherence.csv contains no results")
        if any(not np.all(np.isfinite(data[name])) for name in required_columns):
            raise ValueError("coherence.csv contains nonfinite values")
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(f"Cannot read results: {error}")

    fig, ax = plt.subplots(figsize=(7, 4.5))

    for column, label in [
        ("free", "Free evolution"),
        ("hahn", "Hahn echo (1 pulse)"),
        ("cpmg", f"CPMG ({pulse_count} pulses)"),
        ("udd", f"UDD ({pulse_count} pulses)"),
    ]:
        ax.plot(data["time_s"], data[column], marker="o", label=label)

    ax.set(
        xlabel="Evolution time (s)",
        ylabel="Ensemble coherence magnitude",
        ylim=(0, 1.05),
    )
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()

    try:
        fig.savefig(output, dpi=200)
    except OSError as error:
        parser.error(f"Cannot save plot to '{output}': {error}")
    finally:
        plt.close(fig)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
