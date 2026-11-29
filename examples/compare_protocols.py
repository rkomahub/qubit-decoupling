import json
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


def main():
    """Save a reproducible coherence comparison over evolution time."""
    settings = {
        "seed": 42,
        "realization_count": 100,
        "pulse_count": 4,
        "strength_rad_s": 2.0,
        "correlation_time_s": 0.2,
        "time_step_s": 0.0025,
        "protocols": ["free", "hahn", "cpmg", "udd"],
    }
    rng = np.random.default_rng(settings["seed"])
    rows = [[0.0, 1.0, 1.0, 1.0, 1.0]]

    for index in range(1, 11):
        duration = index / 10
        interval_count = round(duration / settings["time_step_s"])
        coherences = compare_at_duration(duration, interval_count, rng, settings)
        rows.append([duration, *coherences])
        print(f"Completed {duration:.1f} s")

    output_dir = Path(__file__).resolve().parents[1] / "results"
    output_dir.mkdir(exist_ok=True)
    output = output_dir / "coherence.csv"

    np.savetxt(
        output,
        rows,
        delimiter=",",
        header="time_s,free,hahn,cpmg,udd",
        comments="",
    )
    print(f"Saved {output}")

    settings["durations_s"] = [row[0] for row in rows]
    settings["pulse_count_note"] = (
        "Free uses zero pulses; Hahn uses one; pulse_count applies to CPMG and UDD."
    )
    settings_path = output_dir / "settings.json"
    settings_path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {settings_path}")


if __name__ == "__main__":
    main()
