import pytest
import qutip as qt

from qubit_decoupling.coherence import ensemble_coherence


def test_identical_plus_states_have_unit_coherence():
    """Check that identical plus states retain full coherence.

    GIVEN: Two identical normalized plus states.
    WHEN: Their ensemble coherence is calculated.
    THEN: Complex coherence and its magnitude are both approximately one.
    """
    plus = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    coherence, magnitude = ensemble_coherence([plus, plus])

    assert coherence == pytest.approx(1.0)
    assert magnitude == pytest.approx(1.0)


def test_opposite_phases_have_zero_ensemble_coherence():
    """Check that opposite coherence contributions cancel.

    GIVEN: An equally weighted ensemble of plus and minus states.
    WHEN: Their density matrices are averaged to calculate coherence.
    THEN: Complex coherence and its magnitude are approximately zero.
    """
    plus = (qt.basis(2, 0) + qt.basis(2, 1)).unit()
    minus = (qt.basis(2, 0) - qt.basis(2, 1)).unit()

    coherence, magnitude = ensemble_coherence([plus, minus])

    assert coherence == pytest.approx(0.0, abs=1e-12)
    assert magnitude == pytest.approx(0.0, abs=1e-12)


def test_ensemble_coherence_rejects_empty_states():
    """Check that coherence requires a non-empty ensemble.

    GIVEN: An empty collection of states.
    WHEN: Ensemble coherence is requested.
    THEN: ValueError states that the collection must not be empty.
    """
    with pytest.raises(ValueError, match="states must not be empty"):
        ensemble_coherence([])


def test_ensemble_coherence_preserves_complex_phase():
    """Check the sign and imaginary component of complex coherence.

    GIVEN: The normalized state (|0> + i|1>) / sqrt(2).
    WHEN: Coherence is calculated using W = 2*rho[0, 1].
    THEN: W is approximately -i and its magnitude is approximately one.
    """
    state = (qt.basis(2, 0) + 1j * qt.basis(2, 1)).unit()

    coherence, magnitude = ensemble_coherence([state])

    assert coherence == pytest.approx(-1j)
    assert magnitude == pytest.approx(1.0)
