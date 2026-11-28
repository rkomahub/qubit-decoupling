import qutip as qt


def ensemble_coherence(states):
    """Return complex coherence and its magnitude for an ensemble of qubit kets."""
    states = tuple(states)
    if not states:
        raise ValueError("states must not be empty")

    mean_density = sum(qt.ket2dm(state) for state in states) / len(states)
    coherence = complex(2 * mean_density[0, 1])

    return coherence, abs(coherence)
