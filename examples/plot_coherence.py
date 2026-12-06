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
    args = parser.parse_args()
    results_dir = args.results_dir
    required_files = ("coherence.csv", "settings.json")
    missing_files = [
        name for name in required_files if not (results_dir / name).is_file()
    ]
    if missing_files:
        parser.error(
            f"Missing results in '{results_dir}': {', '.join(missing_files)}. "
            "Run the comparison first and pass its output directory."
        )
    settings = json.loads((results_dir / "settings.json").read_text(encoding="utf-8"))
    pulse_count = settings["pulse_count"]
    data = np.genfromtxt(
        results_dir / "coherence.csv",
        delimiter=",",
        names=True,
    )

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

    output = results_dir / "coherence.png"
    fig.savefig(output, dpi=200)
    plt.close(fig)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
