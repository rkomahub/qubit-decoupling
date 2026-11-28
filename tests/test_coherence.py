import pytest
import qutip as qt

from qubit_decoupling.coherence import ensemble_coherence


def test_identical_plus_states_have_unit_coherence():
    """Check that identical plus states retain full ensemble coherence."""
    plus = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

    coherence, magnitude = ensemble_coherence([plus, plus])

    assert coherence == pytest.approx(1.0)
    assert magnitude == pytest.approx(1.0)


def test_opposite_phases_have_zero_ensemble_coherence():
    """Check that equally weighted plus |+⟩ and minus |−⟩ states lose coherence."""
    plus = (qt.basis(2, 0) + qt.basis(2, 1)).unit()
    minus = (qt.basis(2, 0) - qt.basis(2, 1)).unit()

    coherence, magnitude = ensemble_coherence([plus, minus])

    assert coherence == pytest.approx(0.0, abs=1e-12)
    assert magnitude == pytest.approx(0.0, abs=1e-12)


def test_ensemble_coherence_rejects_empty_states():
    """Check that coherence cannot be calculated without any states."""
    with pytest.raises(ValueError, match="states must not be empty"):
        ensemble_coherence([])


def test_ensemble_coherence_preserves_complex_phase():
    """Check the sign and imaginary component of complex coherence."""
    state = (qt.basis(2, 0) + 1j * qt.basis(2, 1)).unit()

    coherence, magnitude = ensemble_coherence([state])

    assert coherence == pytest.approx(-1j)
    assert magnitude == pytest.approx(1.0)
