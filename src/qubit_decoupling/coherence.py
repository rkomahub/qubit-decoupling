"""Calculate ensemble coherence from equally weighted qubit states."""

import qutip as qt


def ensemble_coherence(states):
    """Calculate complex coherence and its magnitude for a qubit ensemble.

    Parameters
    ----------
    states : iterable of qutip.Qobj
        Non-empty collection of normalized single-qubit kets.
        Normalization and qubit dimensionality are assumed, not checked.
        Each state receives equal weight.

    Returns
    -------
    coherence : complex
        Twice the upper-right element of the mean density matrix,
        evaluated in the computational basis of the rotating frame.
    magnitude : float
        Absolute value of coherence. For an initially prepared plus
        state, this is the remaining coherence visibility.

    Raises
    ------
    ValueError
        If states is empty.

    Notes
    -----
    Density matrices are averaged before taking the absolute value.
    Averaging individual coherence magnitudes would discard phase
    differences and fail to describe ensemble dephasing.

    Coherence magnitude is not a general state fidelity. The input
    states are not modified.

    Examples
    --------
    >>> plus = (qt.basis(2, 0) + qt.basis(2, 1)).unit()
    >>> coherence, magnitude = ensemble_coherence([plus, plus])
    >>> round(magnitude, 12)
    1.0
    """
    states = tuple(states)
    if not states:
        raise ValueError("states must not be empty")

    mean_density = sum(qt.ket2dm(state) for state in states) / len(states)
    coherence = complex(2 * mean_density[0, 1])

    return coherence, abs(coherence)
