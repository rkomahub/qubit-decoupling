"""Compare DD protocols and save coherence results with run settings."""

import argparse
import json
import platform
from importlib.metadata import version
from pathlib import Path

import numpy as np
import qutip as qt

from qubit_decoupling.coherence import ensemble_coherence
from qubit_decoupling.evolution import piecewise_evolution_state
from qubit_decoupling.noise import ou_noise
from qubit_decoupling.sequences.cpmg import cpmg_pulse_times
from qubit_decoupling.sequences.hahn import hahn_pulse_times
from qubit_decoupling.sequences.udd import udd_pulse_times


def compare_at_duration(duration, interval_count, rng, settings):
    """Return coherence magnitudes using shared noise across protocols."""
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()
    time_edges = np.linspace(0.0, duration, interval_count + 1)

    protocols = {
        "Free": [],
        "Hahn": hahn_pulse_times(duration),
        "CPMG": cpmg_pulse_times(duration, settings["pulse_count"]),
        "UDD": udd_pulse_times(duration, settings["pulse_count"]),
    }
    final_states = {name: [] for name in protocols}

    for _ in range(settings["realization_count"]):
        detunings = ou_noise(
            sample_count=interval_count,
            time_step=duration / interval_count,
            strength=settings["strength_rad_s"],
            correlation_time=settings["correlation_time_s"],
            rng=rng,
        )

        for name, pulse_times in protocols.items():
            state = piecewise_evolution_state(
                initial_state, time_edges, detunings, pulse_times
            )
            final_states[name].append(state)

    return [ensemble_coherence(states)[1] for states in final_states.values()]


def load_settings(path):
    """Read simulation settings and reject invalid parameters."""
    settings = json.loads(path.read_text(encoding="utf-8"))

    for name in ("seed", "realization_count", "pulse_count"):
        value = settings[name]
        minimum = 0 if name == "seed" else 1
        if type(value) is not int or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")

    for name in ("strength_rad_s", "correlation_time_s", "time_step_s"):
        value = settings[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be numeric")
        if not np.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and non-negative")
        if name != "strength_rad_s" and value == 0:
            raise ValueError(f"{name} must be positive")

    duration_values = settings["durations_s"]
    if not isinstance(duration_values, list):
        raise TypeError("durations_s must be a list of numbers")
    if any(
        isinstance(value, bool) or not isinstance(value, (int, float))
        for value in duration_values
    ):
        raise TypeError("durations_s must contain numbers")

    durations = np.asarray(duration_values, dtype=float)
    if (
        durations.ndim != 1
        or durations.size == 0
        or not np.all(np.isfinite(durations))
        or np.any(durations < 0)
        or np.any(np.diff(durations) <= 0)
    ):
        raise ValueError(
            "durations_s must be finite, non-negative and strictly increasing"
        )

    return settings


def main():
    """Save a reproducible coherence comparison over evolution time."""
    parser = argparse.ArgumentParser(
        description="Compare qubit dynamical decoupling protocols."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).with_name("config.json"),
        help="Path to the simulation configuration JSON.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "results",
        help="Directory for coherence.csv and settings.json.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing simulation result files.",
    )
    args = parser.parse_args()

    output_dir = args.output
    existing = [
        name
        for name in ("coherence.csv", "settings.json")
        if (output_dir / name).exists()
    ]
    if existing and not args.overwrite:
        parser.error(
            f"Output files already exist in '{output_dir}': {', '.join(existing)}. "
            "Choose another directory or use --overwrite."
        )

    try:
        settings = load_settings(args.config)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    rng = np.random.default_rng(settings["seed"])
    rows = []

    for duration in settings["durations_s"]:
        if duration == 0:
            coherences = [1.0] * 4
        else:
            interval_count = max(1, int(np.ceil(duration / settings["time_step_s"])))
            coherences = compare_at_duration(duration, interval_count, rng, settings)

        rows.append([duration, *coherences])
        print(f"Completed {duration:.1f} s")

    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        parser.error(f"Cannot create output directory '{output_dir}': {error}")
    output = output_dir / "coherence.csv"

    try:
        np.savetxt(
            output,
            rows,
            delimiter=",",
            header="time_s,free,hahn,cpmg,udd",
            comments="",
        )
    except OSError as error:
        parser.error(f"Cannot save results to '{output}': {error}")

    print(f"Saved {output}")

    settings["durations_s"] = [row[0] for row in rows]
    settings["pulse_count_note"] = (
        "Free uses zero pulses; Hahn uses one; pulse_count applies to CPMG and UDD."
    )
    settings["software_versions"] = {
        "python": platform.python_version(),
        **{
            package: version(package)
            for package in ("qubit-decoupling", "numpy", "scipy", "qutip")
        },
    }
    settings_path = output_dir / "settings.json"
    try:
        settings_path.write_text(
            json.dumps(settings, indent=2) + "\n",
            encoding="utf-8",
        )
    except OSError as error:
        parser.error(f"Cannot save settings to '{settings_path}': {error}")

    print(f"Saved {settings_path}")


if __name__ == "__main__":
    main()
