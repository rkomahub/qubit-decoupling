# Physical model and numerical methods

[README](../README.md) · [Library API](api.md)

## Rotating reference frame

A rotating reference frame describes the qubit relative to axes rotating about $z$ at a chosen reference angular frequency. If the qubit frequency is $\omega_q(t)$ and the reference frequency is $\omega_{\mathrm{ref}}$, the rotating frame removes the reference rotation. The remaining frequency is the detuning:

$$
\beta(t)=\omega_q(t)-\omega_{\mathrm{ref}}.
$$

Thus, instead of tracking the qubit’s full precession, we track how far its phase drifts relative to the reference. It is a change of mathematical description, not a physical rotation applied to the qubit.

## Qubit evolution

In a rotating reference frame, our model Hamiltonian is

$$
H(t)=\frac{\hbar}{2}\beta(t)\sigma_z,
$$

where detuning $\beta$ is measured in $\mathrm{rad}/s$ and time in seconds, the calculations set $\hbar$ = 1. For constant detuning over an interval $\Delta t$, the propagator is

$$
U(\Delta t)=\exp\left(-i\beta \Delta t \sigma_z/2\right).
$$

The implementation applies this propagator using QuTiP. In particular, for piecewise-constant detuning, evolution is split at every detuning change and pulse time.

## Ideal control pulses

Each pulse applies the Pauli $X$ operator instantaneously. A physical $\pi$ rotation corresponds to the application of $-iX$ operator; omitting the factor $-i$ changes only the global phase, without changing observable predictions. Because

$$
X \sigma_z X = -\sigma_z
$$

a pulse reverses the sign of subsequent phase accumulation in the control frame, also called toggling frame. This latter removes the accumulated action of the pulses from the state description, for instance, a midpoint Hahn echo pulse therefore cancels constant detuning at the final time. For total duration $T$ and $n$ pulses, the pulse schedule timings are:

- *Hahn echo*: $T/2$.
- *CPMG*: $T(j - 1/2)/n$.
- *UDD*: $t_j=T\sin^2\left(\frac{j\pi}{2(n+1)}\right)$.

Where for CPMG and UDD, $j$ runs from $1$ to $n$. These comparisons concern ideal pulse timings under pure dephasing; pulse imperfections and robustness to rotation-axis errors are outside the model.

## Ornstein–Uhlenbeck noise

The OU noise is stationary, Gaussian, and has zero mean, with covariance

$$
\mathbb{E}[\beta(t)\beta(s)]
=\sigma^2 e^{-|t-s|/\tau_c}.
$$

Here $\sigma$  is the stationary standard deviation in $\mathrm{rad}/s$ and $\tau_c$ is the correlation time in seconds. Samples are generated using the sequence

$$
\beta_{k+1}=a\beta_k+\sigma\sqrt{1-a^2}z_k,\qquad a=e^{-\Delta t/\tau_c},
$$

at times $t_k=k\Delta t$. The $z$ values are independent standard-normal random variables and the initial sample is drawn from the stationary distribution 

$$
z_k\sim\mathcal N(0,1),
\qquad
\beta_0\sim\mathcal N(0,\sigma^2).
$$

This update gives exact OU samples at the grid points, in particular, holding each sample constant over an interval approximates the continuous process. In addition to this:

- The simulation divides each requested duration into equal intervals no longer than the configured maximum time step.
- A single seeded NumPy generator supplies all realizations.
- Protocols share trajectories at each duration, while different durations use new ensembles.

## Ensemble coherence

For equally weighted final states,

$$
\bar{\rho}=\frac{1}{N}\sum_k|\psi_k\rangle\langle\psi_k|,
\qquad
W=2\bar{\rho}_{01}=2\left(\frac1N\sum_k \rho^{(k)}_{01}\right),
\qquad
C=|W|.
$$

For the initial plus state $|+\rangle$, $C$ is the remaining coherence visibility, the simulated coherence $W$ is evaluated in the computational basis of the rotating frame. In addition to this:

- The density matrices are averaged before taking the magnitude, indeed, taking each magnitude first would erase phase differences and miss ensemble dephasing.

- The toggling frame removes the accumulated action of the control pulses. After an even number of ideal $X$ pulses, its coherence agrees with the rotating-frame coherence. After an odd number, the two coherences are complex conjugates $W_{\mathrm{rot}}=W_{\mathrm{tog}}^*$; in both cases, their magnitudes agree $C=|W_{\mathrm{rot}}|=|W_{\mathrm{tog}}|$.

To conclude, for free evolution under continuous stationary OU noise, the coherence magnitude reads:

$$
C(T)=\exp\left[
-\sigma^2\left(
\tau_c T-\tau_c^2(1-e^{-T/\tau_c})
\right)
\right].
$$

The statistical accuracy test compares sampled phase factors with this independent analytical prediction.

## Limitations and computational cost

- The model includes only dephasing of a single qubit with ideal, instantaneous pulses. It does not describe energy relaxation, noise along the $x$ or $y$ axes, imperfect pulses, or interactions between qubits.
- A finite number of noise realizations produces statistical fluctuations. Taking the magnitude of the average also tends to overestimate coherence. Small differences between protocols should therefore be interpreted with caution, especially because the example does not report uncertainty estimates.
- There are two separate numerical limitations: finite time steps and a finite number of realizations. More realizations reduce statistical fluctuations; smaller time steps are needed to reduce discretization error.
- The program evolves every realization separately for each protocol and duration. More realizations, protocols, durations, or time intervals increase runtime. It stores the final states for averaging, so memory use increases with the number of realizations and protocols.

## References

- [Ornstein–Uhlenbeck process lecture notes](https://www.math.ucdavis.edu/~hunter/m280_09/ch5.pdf)
- [Dynamical decoupling comparison and UDD timings](https://tf.nist.gov/general/pdf/2349.pdf)
- [QuTiP documentation](https://qutip.readthedocs.io/)