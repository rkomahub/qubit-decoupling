# Qubit Decoupling

<img src="docs/assets/banner.png" alt="Hahn echo on a Bloch sphere" width="300">

*Hahn echo under constant detuning: teal shows phase drift, dotted pink illustrates the π pulse about the x axis, and amber shows refocusing.*

Qubit Decoupling is a small Python library in development for studying how control pulse timing affects coherence in a single qubit.

## Physical model

The qubit experiences a frequency shift along the z axis. The model assumes pure dephasing and ideal, instantaneous π pulses about the x axis. It excludes energy relaxation, pulse imperfections, and interactions between qubits.

Evolution is calculated using QuTiP propagators. Detuning may be constant or piecewise constant, and pulses can occur between noise changes or exactly at their boundaries. Times are expressed in seconds and detunings in radians per second.

## Protocols

- **Free evolution:** evolution without control pulses.
- **Hahn echo:** one midpoint pulse, which refocuses constant detuning.
- **Carr–Purcell–Meiboom–Gill (CPMG):** evenly spaced pulses with half-length delays before the first pulse and after the last.
- **Uhrig dynamical decoupling (UDD):** nonuniform pulse timings, allowing comparison with CPMG at the same duration and pulse count.

## Dependencies

With Python 3 installed, run these commands in Bash from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy qutip matplotlib pytest
```

- **NumPy:** pulse timings and numerical arrays.
- **QuTiP:** qubit states, operators, and evolution.
- **Matplotlib:** banner generation and future comparison plots.
- **pytest:** automated tests.

These commands install the dependencies. Package installation is not yet configured.

## Running the tests

With the virtual environment active, run from the repository root:

```bash
PYTHONPATH=src python -m pytest -v
```

Tests check analytical evolution results, Hahn refocusing, pulse timings, and input validation.

## Current status

Implemented:

- Constant-detuning phase and state evolution.
- Hahn echo, CPMG, and UDD pulse timings.
- Constant and piecewise-constant detuning evolution with ideal X pulses.
- Analytical checks and automated tests.

Planned:

- Ensemble coherence calculation.
- Reproducible generation of time-dependent noise.
- Protocol comparisons with saved numerical results and plots.
- Package installation and a command-line interface.

## License

Released under the MIT License. See [LICENSE](LICENSE).

**Author:** Marco  
**Last updated:** 27 November 2026  
**Status:** In development.