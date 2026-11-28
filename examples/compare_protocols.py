import numpy as np
import qutip as qt

from qubit_decoupling.coherence import ensemble_coherence
from qubit_decoupling.evolution import piecewise_evolution_state
from qubit_decoupling.noise import ou_noise
from qubit_decoupling.sequences.cpmg import cpmg_pulse_times
from qubit_decoupling.sequences.hahn import hahn_pulse_times
from qubit_decoupling.sequences.udd import udd_pulse_times


def main():
    """Compare protocols using identical noise realizations."""
    duration = 1.0
    interval_count = 400
    realization_count = 100
    pulse_count = 4
    rng = np.random.default_rng(42)

    time_edges = np.linspace(0.0, duration, interval_count + 1)
    time_step = duration / interval_count
    initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    protocols = {
        "Free": [],
        "Hahn": hahn_pulse_times(duration),
        "CPMG": cpmg_pulse_times(duration, pulse_count),
        "UDD": udd_pulse_times(duration, pulse_count),
    }
    final_states = {name: [] for name in protocols}

    for _ in range(realization_count):
        detunings = ou_noise(
            sample_count=interval_count,
            time_step=time_step,
            strength=2.0,
            correlation_time=0.2,
            rng=rng,
        )

        for name, pulse_times in protocols.items():
            state = piecewise_evolution_state(
                initial_state, time_edges, detunings, pulse_times
            )
            final_states[name].append(state)

    print(f"Duration: {duration} s; realizations: {realization_count}")
    for name, states in final_states.items():
        _, magnitude = ensemble_coherence(states)
        print(f"{name:5s}: coherence = {magnitude:.4f}")


if __name__ == "__main__":
    main()
