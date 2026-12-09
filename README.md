# Qubit Decoupling

<img src="docs/assets/banner.png" alt="Hahn echo on a Bloch sphere" width="250">

*Hahn echo under constant detuning: teal shows phase drift, dotted pink illustrates the pi-pulse about the x-axis, and amber shows refocusing.*

A small Python library for studying how control pulse timing affects coherence in a single qubit.

## Physical model

The qubit experiences a frequency shift along the z-axis and the model assumes pure dephasing and ideal, instantaneous pi-pulses about the x-axis; it excludes energy relaxation, pulse imperfections, and interactions between qubits. QuTiP propagators describe evolution under constant or piecewise-constant detuning. Pulses may occur between detuning changes or exactly at their boundaries. Times are expressed in seconds and detunings in radians per second.

## Protocols

- **Free evolution:** no control pulses.
- **Hahn echo:** one midpoint pulse, which refocuses constant detuning.
- **CPMG:** evenly spaced pulses with half-length delays before the first pulse and after the last.
- **UDD:** nonuniform Uhrig pulse timings.

By default, the comparison uses one pulse for Hahn echo and four pulses each for CPMG and UDD.

See the [library API](docs/api.md) for function inputs, outputs, units, assumptions, and validation rules.

See the [physical model and numerical methods](docs/theory.md) for the Hamiltonian, reference frames, pulse timings, noise model, coherence definition, and numerical limitations.

## Repository structure

```text
qubit-decoupling/
├── README.md
├── LICENSE
├── pyproject.toml
├── .gitignore
├── .github/workflows/tests.yml   # Automated tests on GitHub
├── src/qubit_decoupling/
│   ├── evolution.py              # Free and pulsed qubit evolution
│   ├── noise.py                  # Ornstein–Uhlenbeck noise
│   ├── coherence.py              # Ensemble coherence
│   └── sequences/
│       ├── hahn.py
│       ├── cpmg.py
│       └── udd.py
├── tests/                        # Unit, integration, and CLI tests
├── examples/
│   ├── config.json               # Simulation parameters
│   ├── compare_protocols.py      # Generate numerical results
│   └── plot_coherence.py         # Plot saved results
├── docs/
│   ├── api.md                    # Function reference
│   ├── theory.md                 # Physics and numerical methods
│   └── assets/banner.png
└── scripts/
    └── generate_banner.py
```

Package initialization files are omitted for brevity. Simulation outputs are generated in the selected results directory and are not tracked by Git.

## Installation

Requires Python 3.11 or later. Development and testing have been performed on Ubuntu/WSL with Python 3.14.

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/rkomahub/qubit-decoupling.git
cd qubit-decoupling
python3 -m venv .venv
source .venv/bin/activate
```

Install the library with the example and testing dependencies:

```bash
python -m pip install -e ".[examples,test]"
```

The editable installation makes local source changes available without reinstalling. For a regular installation, omit `-e`.

Dependencies are declared in `pyproject.toml`:

- **NumPy:** numerical arrays, pulse timings, and random sampling.
- **QuTiP:** quantum states, operators, and evolution.
- **Matplotlib:** plotting, installed through the `examples` extra.
- **pytest:** testing, installed through the `test` extra.

Installation, dependency checks, and the test suite are verified on GitHub-hosted Ubuntu runners with Python 3.11 and 3.14.

## Library example

Apply Hahn echo to a qubit under constant detuning:

```python
import qutip as qt

from qubit_decoupling.evolution import evolve_with_pulses
from qubit_decoupling.sequences.hahn import hahn_pulse_times

initial_state = (qt.basis(2, 0) + qt.basis(2, 1)).unit()

final_state = evolve_with_pulses(
    initial_state,
    detuning=2.0,
    duration=1.0,
    pulse_times=hahn_pulse_times(1.0),
)

print(abs(initial_state.overlap(final_state)) ** 2)
```

The squared overlap should be approximately 1 thus the midpoint pulse refocuses constant detuning for this initial state.

## Reproduce the comparison

With the virtual environment active, run from the repository root:

```bash
python examples/compare_protocols.py --config examples/config.json --output results/run_01
python examples/plot_coherence.py results/run_01
```

Use `--output` to keep separate simulation runs in different directories. Pass the same directory to the plotting script. Relative paths are resolved from the current working directory. Without these arguments, both scripts use the repository's `results/` directory.

Selecting a new output directory does not move or delete previous results. Files in `results/` and `results/run_01/` belong to separate runs. Use a different directory for each run you want to preserve.

- Simulation parameters are defined in [examples/config.json](examples/config.json). Edit this file or pass another JSON file using `--config`.
- The `time_step_s` parameter specifies the maximum noise interval length; each evolution duration is divided into equal intervals no longer than this value.
- The `pulse_count` parameter applies to CPMG and UDD; Hahn echo always uses one pulse.

The first command simulates stationary Ornstein–Uhlenbeck noise and compares the protocols. The second plots the saved results without repeating the simulation. The current example uses:

- Seed: 42.
- Noise realizations: 100 per duration.
- Noise standard deviation: 2 rad/s.
- Correlation time: 0.2 s.
- Maximum noise interval length: 0.0025 s.
- Evolution durations: 0 to 1 s in 0.1 s increments.

At each positive duration, all protocols receive the same noise realizations. Different durations use new ensembles. Generated files are stored in the selected output directory:

- `coherence.csv`: time and ensemble coherence magnitudes.
- `settings.json`: simulation parameters, pulse-count information, and Python, library, NumPy, SciPy, and QuTiP versions.
- `coherence.png`: comparison figure.

Plot labels read the pulse count from the saved settings. Generated results are ignored by Git. Existing output files are protected from replacement. Choose a new directory or pass `--overwrite` to the corresponding script.

## Interpreting coherence

- For equally weighted final states, the library averages their density matrices and returns the complex coherence $W=2\bar{\rho}_{01}$ and its magnitude $|W|$.
- For the initial state |+⟩, magnitude 1 means full coherence and magnitude 0 means complete ensemble dephasing. The average is calculated before taking the magnitude.
- Finite ensembles cause fluctuations, so curves need not decrease monotonically. Small differences between CPMG and UDD in this example do not establish a general ranking.

## Running the tests

From the repository root:

```bash
python -m pytest -v
python -m pip check
```

Tests cover analytical evolution results, Hahn refocusing, pulse timings, input validation, noise reproducibility, and ensemble coherence. An additional statistical check compares free-evolution coherence from sampled Ornstein–Uhlenbeck noise with its analytical prediction, allowing for finite-ensemble fluctuations and time discretization.

## Current status

Implemented:

- Constant-detuning phase and state evolution.
- Hahn echo, CPMG, and UDD pulse timings.
- Piecewise-constant detuning evolution with ideal X pulses.
- Reproducible Ornstein–Uhlenbeck noise generation.
- Ensemble coherence calculation.
- Comparison over multiple durations.
- Saved numerical results and separate plotting.
- Package installation and declared dependencies.
- External JSON configuration with input validation.

Verified from a fresh GitHub clone using a regular installation in a new virtual environment on Ubuntu/WSL with Python 3.14.4: all 96 tests passed, the comparison and plot were generated, and importing outside the repository worked.

## License

Released under the MIT License. See [LICENSE](LICENSE).

**Author:** Marco Benazzi

**Last updated:** 6 December 2026

**Status:** In development.