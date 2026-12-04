# The Quantum Poisson Circuit, and the Coupled Schrödinger–Poisson Loop

**Results note — 2026-12-04.** Companion to `poisson_circuit.py` and
`schrodinger_poisson.py` (Field in Code). Written for the paper: the
model, the construction, the numbers, and the limits, in that order.
All runs are on the Qiskit Aer **simulator** (Qiskit 2.6.2, Aer
0.18.4, statevector unless a shot count is stated). No hardware run is
claimed anywhere in this note.

## 1. Why this experiment exists

Cao, Papageorgiou, Petras, Traub & Kais published the quantum Poisson
algorithm and its circuit design in 2013 [1]. Our research shelf
(2026-12-04) found no published end-to-end test of that circuit, and
no published demonstration of the coupled Schrödinger–Poisson loop
with a quantum circuit solving the Poisson step. David's direction:
if they have not actually tested it, build it and test it ourselves,
and put the results in the paper. This note is the test.

## 2. The Poisson circuit

**Problem.** −u″ = f on (0, 1), u(0) = u(1) = 0, discretised on
N = 4 interior points (h = 1/5): A x = b with A = T/h², T the
tridiagonal (2, −1) matrix. The factor 1/h² is a global scalar — it
scales the solution but cannot change its direction, and a quantum
solver returns a state, i.e. a direction — so the circuit solves
T x = b, and the solution's magnitude is recovered afterwards from
the ancilla's success probability via the ideal-algorithm identity
P(ancilla = 1) = C²‖T⁻¹b̂‖².

**Construction** (Cao et al.'s, the HHL template specialised to the
Poisson matrix's own structure):

1. |b⟩ prepared by explicit rotations (a rotation tree; no black-box
   state initialiser).
2. Quantum phase estimation of U = exp(2πiTτ), τ = 1/4, on a 5-qubit
   phase register. T is diagonalised by the discrete sine transform,
   T = VΛVᵀ, with the analytic spectrum
   μ_j = 2 − 2cos(jπ/5) = {0.381966, 1.381966, 2.618034, 3.618034}.
   The controlled evolution is V · (controlled diagonal phases) · Vᵀ;
   controlling only the diagonal is exactly controlled-U, since the
   control-off branch gives VIVᵀ = I. Calibration, run before any
   solve: an eigenvector input peaks the phase register at
   round(8μ_j) = {3, 11, 21, 29} with 98.98% of the weight on the
   nearest grid point, for all four modes.
3. Eigenvalue inversion in-circuit: a 31-entry rotation lookup keyed
   to the phase register's value y applies
   RY(2 arcsin(min(1, C/μ̃(y)))) to the ancilla, with
   μ̃(y) = y/(2^m τ) = y/8 — the value phase estimation actually
   wrote, not the exact eigenvalue — and the rotation constant
   C = 0.35 ≤ μ_min = 0.381966.
4. Inverse phase estimation; postselect ancilla = 1.

**Registers:** 2 system + 5 phase + 1 ancilla = 8 qubits. At basis
gates (u3, cx) the circuit is 2,763 operations, depth 1,695.

**What is oracle and what is not.** The sine transform and the
diagonal phases are built from the grid operator's analytic spectrum
— knowledge the algorithm is allowed, used by Cao et al. in the same
way. What is never computed classically is T⁻¹b: no classical inverse
and no answer-state preparation occurs anywhere on the circuit's
path. The classical (numpy) solve appears only as the referee the
circuit is scored against.

**Results** (statevector; referee = numpy solve of the same system):

| Right-hand side | P(success) | State fidelity vs classical | Recovered-solution relative error |
|---|---|---|---|
| b = (1, 1, 1, 1) | 0.8230 | 0.99999966 | 0.0167 |
| b = first sine mode | 0.8679 | 1.00000000 (8 places) | 0.0167 |
| b = (1, 2, 0.5, 0.25) | 0.6463 | 0.99999787 | 0.0166 |

For b = (1, 1, 1, 1) the classical solution is exactly (2, 3, 3, 2);
the circuit recovers (2.0316, 3.0512, 3.0512, 2.0316). The direction
is right to ~3×10⁻⁴ per component; the magnitude overshoots by a
systematic **+1.7%** in all three cases. The mechanism is named, not
hidden: the recovered norm is √P(success)/C, P(success) is a sum of
terms in 1/μ², and 1/μ² is convex — so phase estimation's smearing of
each eigenvalue estimate biases the sum upward. The bias is a
measured property of 5-bit phase estimation, reported here so the
paper reports it too.

Shot readout (8,192 shots, seed 20261204): 6,637 shots survive
postselection (81.0%, against the statevector's 82.3% success
probability — within shot noise); the estimated |x_j|² distribution
is within L1 = 0.0061 of the exact distribution. Phase-register
leakage — ancilla = 1 weight whose phase register did not return to
zero after uncomputation — is 1.5×10⁻³ of total probability, the
finite-width cost of the phase register, reported rather than
rounded away.

**Verdict: AGREE.** The circuit inverts the discretised Poisson
operator, for right-hand sides it was not tuned on, to the precision
its phase register affords — and that precision is quantified above,
not asserted.

## 3. The coupled Schrödinger–Poisson loop

**Model** (dimensionless: ħ = m* = 1; charge and permittivity folded
into one coupling constant — a toy model, named as one). One electron
confined in one dimension on the same grid (N = 4, h = 1/5):

- Schrödinger step: H = −½ d²/dx² + V, discretised T/(2h²) + diag(V);
  ground state ψ; density n_k = |ψ_k|² (grid normalisation).
- Poisson step: the Hartree potential solves −V_H″ = s·n,
  discretised (T/h²)V_H = s·n, coupling s = 60.
- External potential: harmonic bowl V_ext = ½(2π)²(x − ½)².
- Self-consistency: V = V_ext + V_H, simple mixing α = 0.5 on V_H,
  until max|ΔV| < 10⁻⁹ or 500 iterations.

**The two loops differ in exactly one component**: who solves the
Poisson step. Classical loop: numpy. Quantum loop: the circuit of
§2, every iteration (the circuit solves T x = b; with A = T/h² the
Hartree potential is V_H = h²·x_recovered). Mixing, tolerance, cap,
and model are identical.

**Honest labelling of the Schrödinger step.** It is *not* a quantum
eigensolver, in either loop. The ground state is obtained by
classical diagonalisation; in the quantum loop it is then prepared on
a 2-qubit circuit by explicit rotations and the preparation fidelity
measured — 1.0 to machine precision, as exact rotations must give.
The circuit carries the state; it does not find it. The iteration's
control (mixing, convergence test) is classical in both loops. The
loop is a hybrid loop — the architecture, stated plainly.

**Results:**

| Quantity | Classical loop | Quantum loop | Difference |
|---|---|---|---|
| Iterations to converge (tol 10⁻⁹) | 31 | 31 | 0 |
| Ground energy E₀ | 7.241841 | 7.272282 | 0.030441 (0.42%) |
| Final potential V | [2.9765, 2.2775, 2.2775, 2.9765] | [2.9976, 2.3114, 2.3114, 2.9976] | max 0.033843 (~1.4%) |
| Final density n | [0.133279, 0.366721, 0.366721, 0.133279] | [0.133367, 0.366633, 0.366633, 0.133367] | L1 3.53×10⁻⁴, max 8.8×10⁻⁵ |

The classical fixed point satisfies its own Poisson equation to a
residual below 10⁻⁶, as it must. The quantum loop converges in the
same number of iterations to a *neighbouring* fixed point: its
potential sits ~1.4% above the classical one, carrying the Poisson
circuit's measured quantisation error (§2's eigenvalue rounding and
magnitude bias) through the loop unchanged in character. The density
— the physical observable — agrees far more tightly (L1 3.5×10⁻⁴),
because the ground state responds weakly to a smooth, near-uniform
shift of the potential that confines it.

**Verdict: AGREE**, with the offset named as part of the result: the
loops agree on the physics — same iteration count, densities to
3.5×10⁻⁴, energies to 0.4% — and the potential offset is the measured
price of solving the Poisson step with 5 phase qubits. Widening the
phase register is the known lever on that price; the instance of
record stands as built, and nothing in this note was tuned after the
fact to make the two columns closer.

## 4. Limits, stated for the paper

- **Grid.** N = 4 interior points is a demonstration instance, not a
  production solver. The construction is parametric, but at larger N
  the smallest eigenvalue falls toward the phase register's
  quantisation floor (at N = 8, μ_min = 0.121 would sit at y ≈ 1 on
  this register) and the rotation lookup deepens exponentially in the
  phase width. Both constraints are stated, not solved, here.
- **Simulator, not hardware.** Every number above is Aer statevector
  or seeded Aer sampling — ideal gates, no decoherence, no readout
  error. A hardware run would spend runtime units against the team's
  IBM allocation and is a separate, gated step; none is claimed.
- **Circuit vs preparation vs control.** In-circuit: the Poisson
  inversion (phase estimation + lookup + uncomputation), and the
  ground state's rotation-tree preparation. Classical, by design and
  labelled: the ground state's diagonalisation, the iteration
  control, and all scoring. The quantum claim of this note is exactly
  the Poisson inversion and the coupled loop closed around it —
  nothing wider.

## 5. Tests and bench

`test_poisson_circuit.py` 11/11, `test_schrodinger_poisson.py`
10/10, including the asymmetric-RHS fidelity check (a state-preparation
cheat keyed to the demo right-hand side would fail it) and a floor on
the potential offset (an offset of exactly zero would mean the
quantum step was not really taken). Full bench after this build:
**126/126** across nine suites (12/31/11/18/7/14/12/11/10), no
regressions. Both modules are registered in `modules.py` ("poisson",
"schrodinger_poisson") and logged in `LEARNING-LOG.md` (2026-12-04).

## 6. Hardware addendum — the preparation circuit on ibm_kingston (2026-12-04)

The header of this note says no hardware run is claimed; that now
has exactly two exceptions, recorded here so the paper carries
them. The coupled loop remains a simulator result (§2–§4
unchanged). What ran on hardware is, first, the standalone
ground-state **preparation** circuit of §3 — the quantum loop's
converged ground state, prepared by exact rotations; preparation,
not eigensolving, the same labelling §3 insists on — and, second,
the full Poisson circuit itself (§6b below). The circuit ran
in its basis-transpiled form
(`ground_state_preparation_kingston_transpiled.qasm`); the logical
form was rejected by the platform before execution (error 1517 —
the platform's own transpilation produced an out-of-range RZZ gate;
full record in `HARDWARE-RUN-PACKAGE-ADDENDUM-1517.md`).

| Field | Value |
|---|---|
| Job | dc9g0rg6hquc73a5vj00 |
| Backend | ibm_kingston |
| Shots | 4,096 |
| Submitted → completed | 2026-12-04T18:03:27Z → 18:03:34Z (3 s on the QPU) |
| Usage | 0.04621 RU |

Full counts (every bitstring; the file's measurement lines carry
the layout permutation, so the decode reads as-is):
{"00": 653, "01": 1443, "10": 1468, "11": 532}.

| State | Readback | Prepared (statevector) | Deviation |
|---|---|---|---|
| 00 | 0.15942383 | 0.13336707 | +0.02605676 |
| 01 | 0.35229492 | 0.36663293 | −0.01433801 |
| 10 | 0.35839844 | 0.36663293 | −0.00823449 |
| 11 | 0.12988281 | 0.13336707 | −0.00348426 |

**Verdict: AGREE**, under the team's adopted hardware-noise
criterion (2026-12-03: per-state readback within 0.05 of prepared,
and option-state fidelity ≥ 95%). Max |deviation| 0.02605676,
inside the 0.05 arm on all four states; every shot landed on one of
the four prepared states (option-state fidelity 100%), and the
distribution fidelity (Σ√(p·q))² = 0.998626 (99.86%). The excess
weight sits entirely in 00 — consistent with relaxation toward
|00⟩, reported as the device's noise, not adjusted away. The
preparation the coupled loop performs on the simulator is the
preparation the hardware performed, to within that noise.

Balance note: the trial balance read 9.826809 RU at 12:01 CST,
down 0.028334 from 9.855143 around the failed logical job
(dc9frnkaia7s73epqhsg, usage still "Not yet finalized" — the
0.028334 is PROVISIONAL, unattributed-final). This run used
0.04621 RU; expected remaining ≈ 9.7806 RU, not re-read since.

## 6b. Hardware addendum — the full Poisson circuit on ibm_kingston (2026-12-04)

The Poisson circuit of §2 has now run on hardware as well, in its
basis-transpiled LITE Kingston form
(`poisson_kingston_transpiled_LITE.qasm` — 10,267 ops, depth
5,503, 2,140 CZ; statevector-verified identical to the logical
circuit: exact slice 0.8214864227, postselected fidelity
0.99999966). The Composer route could not submit it (the page's
run step fails under a ~10k-operation circuit in every browser
session tried); it was submitted from David's laptop via Qiskit
Runtime (`submit_poisson_run1.py`). Full record:
`HARDWARE-RUN-PACKAGE-ADDENDUM-LITE.md`, "Run 1 — COMPLETE";
result file `poisson_run1_result.json`.

| Field | Value |
|---|---|
| Job | dc9ju706hquc73a66o1g |
| Backend | ibm_kingston |
| Shots | 4,096 |
| Submitted → completed | 2026-12-04T22:30:51Z → 22:31:12Z |
| Usage | 4 as recorded by the script from `job.usage()` (seconds); the per-job RU figure awaits a platform balance read (balance before this run: 9.780599 RU) |
| Counts | All 256 bitstrings observed, sum 4,096 (full counts in the addendum and the result file) |

Decode (count strings read `anc phase4…phase0 sys1 sys0`, the
layout permutation baked into the file):

| Quantity | Hardware | Noise model (package §2) | Simulator |
|---|---|---|---|
| Solution slice (anc = 1, phase = 00000) | 81 shots = 0.019775 | 0.053955 | 0.8214864227 |
| anc = 1, any phase | 0.476318 | 0.488 | 0.8230150898 |
| Phase leakage | 0.456543 | — | 0.0015286671 |
| Postselected distribution | [0.197531, 0.259259, 0.358025, 0.185185] | [0.2308, 0.2760, 0.3394, 0.1538] | [0.153579, 0.346421, 0.346421, 0.153579] |
| Postselected L1 vs exact | 0.1738 | 0.154 | — |
| Postselected fidelity vs classical direction | 0.989482 | — | 0.99999966 |

**Stated honestly:** no pass bar was pre-set for this job, and
the readout is noise-dominated — a 1.98% kept slice against the
simulator's 82.15%, below the noise model's 5.4% expectation and
above the fully mixed floor of 1.5625%. That is the pre-registered
expectation for a 2,140-CZ algorithmic circuit on this hardware
class, measured rather than assumed: the ancilla marginal matches
the model's decoherence signature (47.6% vs 48.8%), and the
postselected echo's L1 (0.174) sits in the model's predicted
class (0.154). The simulator's AGREE for the Poisson construction
(§2) is unchanged; the hardware datum now stands beside it in the
paper, labelled as what it is.

## References

[1] Y. Cao, A. Papageorgiou, I. Petras, J. Traub, and S. Kais,
"Quantum algorithm and circuit design solving the Poisson equation,"
*New Journal of Physics* 15, 013021 (2013).
DOI: 10.1088/1367-2630/15/1/013021. arXiv:1207.2485.

[2] A. M. Harrow, A. Hassidim, and S. Lloyd, "Quantum algorithm for
linear systems of equations," *Physical Review Letters* 103, 150502
(2009). (The template the Poisson construction specialises.)

[3] J. H. Luscombe, A. M. Bouchard, and M. Luban, "Electron
confinement in quantum nanostructures: Self-consistent
Poisson-Schrödinger theory," *Physical Review B* 46, 10262–10268
(1992). (The classical coupled model.)
