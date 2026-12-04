# Hardware Run Package — Quantum Poisson Circuit + Coupled-Loop Ground-State Preparation

**Prepared 2026-12-04.** David approved both experiments for real IBM
Quantum hardware on 2026-12-04 (11:16 CST), overriding the
closed-unspent ruling (S-02) **for these two experiments only**.
Trial window closes ~2026-12-08; balance at preparation time:
**9.855143 RU** of 10. This package prepares everything; it submits
nothing and spends nothing. Submission happens only through the
working route in §3, at David's word.

Companion files, all in this folder:

| File | What it is |
|---|---|
| `poisson_hardware.qasm` | **Primary paste file.** OpenQASM 3 export of the Poisson circuit exactly as built by `poisson_circuit.py` (b = (1, 1, 1, 1), the instance of record), with all 8 qubits measured. 77,596 bytes. |
| `ground_state_preparation.qasm` | OpenQASM 3 export of the coupled loop's prepared ground-state circuit (§1b). 256 bytes. |
| `poisson_transpiled_marrakesh.qasm` | Fallback only: the Poisson circuit pre-transpiled locally for FakeMarrakesh (physical-qubit layout from a calibration snapshot). Use only if the Composer rejects the logical export. 135,339 bytes. |
| `POISSON-AND-COUPLED-RESULTS-2026-12-04.md` | The simulator results note — the numbers this hardware run is compared against. |

Environment used to prepare this package: `~/workspace/quantum/venv`,
Qiskit 2.6.2, Aer 0.18.4, qiskit_ibm_runtime 0.51.0 (fake backends
only — the REST API route is walled, BXNIM0415E, proven 2026-12-03;
it was not touched and must not be retried).

---

## 1. What runs on hardware — and what honestly cannot

### 1a. The Poisson circuit — runs as one job

`poisson_hardware.qasm` is `QuantumPoisson().circuit([1, 1, 1, 1])`
from `poisson_circuit.py`, exported to OpenQASM 3 by Qiskit's
exporter (all custom constructs — the sine-transform unitaries, the
inverse QFT, the 31 five-controlled RY lookup gates — are decomposed
into standard-gate definitions in the file; no matrix literals).
One deliberate addition versus the module's own Aer counts run: **all
8 qubits are measured**, not just ancilla + system. The measurement
layout (classical register `out`, Qiskit count-string order, leftmost
character = highest classical bit):

```
string:  [anc] [phase4 phase3 phase2 phase1 phase0] [sys1 sys0]
out bit:   7        6      5      4      3      2       1    0
```

The wider measurement is what makes the full noise-state split (F-1,
§4) and the hardware phase-register leakage directly readable from
one job. The solution slice is ancilla = 1 AND phase = 00000; the
system bits of that slice are the recovered |x_j|² distribution.

Simulator reference (statevector, from the results note): P(success)
= 0.8230, postselected state fidelity 0.99999966 vs the classical
solve (2, 3, 3, 2), phase leakage 1.5×10⁻³, exact distribution
[0.1538, 0.3462, 0.3462, 0.1538].

### 1b. The coupled Schrödinger–Poisson loop — CANNOT run end-to-end on hardware; scoped honestly

The coupled loop does not run on hardware, and this package does not
pretend otherwise. Its structure forbids it: 31 iterations, each one
a classical diagonalisation feeding a full 8-qubit Poisson circuit
whose recovered solution feeds classical mixing that sets the next
iteration's circuit. There is no session mechanism on the Composer
route for that classical feedback loop, and each iteration would be
a separate job in any case. The loop is a hybrid loop by design —
classical control is part of its architecture, on the simulator
exactly as it would be anywhere else (see the module header of
`schrodinger_poisson.py`).

The hardware item for the coupled work is therefore scoped to the
two things that are genuinely circuits:

1. **The loop's quantum step itself** — the Poisson circuit of §1a.
   It is the identical circuit the loop calls every iteration
   (the loop's right-hand sides are densities rather than
   (1, 1, 1, 1), but the circuit, its registers, and its depth are
   the same object).
2. **One prepared ground-state circuit from the loop's converged
   potential** — `ground_state_preparation.qasm`. The quantum loop
   converged (31 iterations, simulator) to the potential
   V = [2.9976, 2.3114, 2.3114, 2.9976]; its ground state is
   ψ = (−0.365195, −0.605502, −0.605502, −0.365195),
   E₀ = 7.272282, |ψ|² = [0.133367, 0.366633, 0.366633, 0.133367].
   The circuit is the house rotation-tree preparation of that ψ on
   2 qubits (logical depth 5; transpiled depth 12, 2 CZ — see §2).
   **Labelled, here and everywhere: preparation, not eigensolving.**
   The ground state was found by classical diagonalisation; the
   circuit carries the state, it does not find it. Expected hardware
   readout is simply the density above, read as counts.

## 2. Transpile reality check — the expectation, stated before any RU is spent

The Poisson circuit was transpiled locally (optimisation level 3,
seed 20261204) against the published fake backends for the three
127-qubit Heron-class machines of the Dec 3 runs. No API was used.

| Backend (fake snapshot) | Depth | Total ops | 2-qubit (CZ) | Scheduled gate duration |
|---|---|---|---|---|
| FakeMarrakesh | 5,586 | 10,350 | 2,174 | 193 µs |
| FakeKingston | 5,575 | 10,357 | 2,174 | 181 µs |
| FakeFez | 5,777 | 10,471 | 2,174 | 186 µs |

(Logical circuit: 2,763 ops, depth 1,695 at (u3, cx) basis.
Scheduled duration is gates only — measurement and reset add more.
Fake-backend calibrations are a snapshot, not the day's values; the
shape of the result does not depend on the snapshot.)

**The verdict, plainly: the Poisson readout on current hardware
will be noise-dominated.** The arithmetic, with its assumptions
named: at a representative Heron-class CZ error of ~0.3%, the
probability of traversing all 2,174 CZ gates with no error is
(1 − 0.003)^2174 ≈ 0.15%; at 0.2% it is ≈ 1.3%. The circuit's
193 µs gate schedule is the same order as Heron-class coherence
times, so phase coherence is largely spent before the circuit ends.
No optimisation level fixes this; it is the depth, not the tooling.

This was quantified, not just argued. The transpiled Marrakesh
circuit was run under FakeMarrakesh's own noise model on Aer,
4,096 shots (the planned shot count):

| Quantity | Ideal (simulator) | Noise-model expectation |
|---|---|---|
| Shots in the solution slice (anc = 1, phase = 00000) | 82.30% | **5.4%** (221 of 4,096) |
| Ancilla = 1, any phase value | 82.30% | 48.8% (1,999 of 4,096 — the ancilla marginal collapses toward ½, the signature of a decohered register) |
| Postselected distribution | [0.1538, 0.3462, 0.3462, 0.1538] | [0.2308, 0.2760, 0.3394, 0.1538] |
| L1 distance vs exact | 0.0061 (Aer, 8,192 shots) | **0.154** |

Reference floor: a fully mixed state would put 1/64 ≈ 1.56% of
shots in the solution slice (~64 of 4,096); the noise model puts
5.4% there, so a distorted echo of the answer survives — an L1 of
0.154 against the slice's own shot-noise scatter of roughly 0.09 at
221 kept shots. An echo, not a solve.

**What the run is therefore worth, stated in advance:** it converts
the simulator's AGREE into a measured hardware datum — the actual
kept fraction, leakage, and distribution of a 2,174-CZ-gate
algorithmic circuit on a real Heron machine, recorded in full. That
number belongs in the paper beside the simulator numbers, labelled
as what it is. It is not expected to reproduce the simulator's
precision, and §4's comparison plan does not pretend it will.

The ground-state preparation circuit is the opposite case: depth 12
transpiled, 2 CZ gates. It should read back within the adopted
Dec 3 noise tolerance, and §4 holds it to exactly that.

## 3. Submission plan — the working route only

Route: **David's signed-in Chrome on the IBM Quantum Platform,
Circuit Composer / OpenQASM editor** — the route of the Dec 3 runs
(superposition, Deutsch–Jozsa, the Gate). The REST API route is
permanently walled (BXNIM0415E); do not retry it, do not ask for
another key.

Order and settings:

1. **Poisson job first** (it is the headline and the trial window
   is the constraint). In the platform's OpenQASM editor, paste the
   full contents of `poisson_hardware.qasm` (sibling file — the
   QASM is deliberately not inlined in this document; at 77.6 KB it
   travels as a file). If the import rejects any construct, fall
   back to `poisson_transpiled_marrakesh.qasm` and record in the
   log that the fallback was used.
2. **Backend choice:** any of ibm_marrakesh, ibm_kingston, ibm_fez
   (all 127-qubit Heron class, all ≥ 8 qubits, transpiled depths
   within 4% of each other — §2). Choose the **least busy** at
   submission time by the platform's queue listing. No other
   criterion separates them for this circuit.
3. **Shots: 4,096.**
4. **Verify before trusting (the Dec 3 Deutsch–Jozsa lesson):**
   after submission, open the job's circuit view and confirm the
   submitted circuit is the Poisson circuit (8 qubits, the DST/QPE
   structure) before reading anything into the counts. A wrong
   circuit read as a right one is the one unforgivable error in
   this protocol.
5. **The moment the job completes, record the per-job RU figure
   from the job page into the logging sheet (§4) before leaving
   the session** (audit fix F-2 — the Dec 3 morning jobs were never
   split, and that gap is permanent; it does not happen again).
6. **Ground-state preparation job second:** paste
   `ground_state_preparation.qasm`, same backend if the queue is
   kind, 4,096 shots, same logging. (2 qubits; the platform minimum
   backend size is irrelevant — it runs anywhere in the class.)
7. Copy the **full counts** (every bitstring) out of each job into
   the measurement log per §4 before closing the session.

## 4. Logging sheet — F-1 and F-2 implemented

One record per job, filed in `field-in-code/measurement-logs/` as
JSON alongside the Dec 3 Gate logs, plus a summary row in
`LEARNING-LOG.md` with the AGREE/DISAGREE discipline applied as
measured.

**Per-job fields (all mandatory):**

| Field | Notes |
|---|---|
| `job_id` | From the job page, verbatim. |
| `backend` | e.g. `ibm_marrakesh`. |
| `submitted_utc` / `completed_utc` | Timestamps from the job page; add local (America/Vancouver) equivalents in the summary row. |
| `shots` | 4,096. |
| `circuit_file` | Which .qasm file was pasted (logical or the transpiled fallback). |
| `circuit_verified` | Yes/no — the §3 step-4 circuit-view check, done before counts were read. |
| **`runtime_units`** | **F-2: the per-job RU figure shown by the platform for THIS job, recorded at run time.** Never an aggregate, never reconstructed later. |
| `balance_after` | RU balance after the job, if shown. |
| **`counts`** | **F-1: the FULL counts object — every observed bitstring with its count, pasted verbatim from the job (up to 256 strings for the Poisson job, 4 for the preparation job). No summary, no top-N, no rounding. Unobserved strings are zero by implication against `shots`.** |

**Decoding (Poisson job).** Count strings read
`anc phase4 phase3 phase2 phase1 phase0 sys1 sys0` (§1a). From the
full counts compute, and record beside them:

- kept fraction, solution slice: count(anc = 1, phase = 00000) / shots — simulator reference 0.8230; noise-model expectation ≈ 0.054.
- kept fraction, ancilla = 1 any phase — simulator (module's Aer definition) 0.8230; noise-model expectation ≈ 0.488.
- phase leakage on hardware: count(anc = 1, phase ≠ 00000) / shots — simulator reference 1.5×10⁻³.
- postselected distribution: system bits within the solution slice, normalised — exact [0.1538, 0.3462, 0.3462, 0.1538]; report its L1 distance to exact.

**Comparison plan and verdict framing.** The adopted Dec 3
tolerance (per-option-state readback within 0.05 of prepared,
option-state fidelity ≥ 95%) was written for shallow circuits and
applies **as-is to the preparation job**, whose expected distribution
is the density [0.133367, 0.366633, 0.366633, 0.133367].

For the Poisson job, no pass is pre-set that the physics will not
meet. The comparison is reported in three columns — simulator
(statevector), noise-model expectation (this package, §2), and
hardware as measured — and the verdict is written from the measured
column: agreement or disagreement with the simulator result **as
measured**, with the noise-model column there so a decoherence
result is never mistaken for a construction bug, and a construction
bug is never excused as decoherence (the §3 step-4 circuit
verification is what separates those two cases). Whatever the
numbers are, they go in the log and the paper as they stand.

## 5. RU estimate

Stated as an estimate, with its basis: the Dec 3 Gate job —
4,096 shots, shallow 4+-qubit circuit, ibm_marrakesh — cost
0.046392 RU. The Poisson circuit's per-shot gate schedule is
193 µs, roughly an order of magnitude beyond a shallow circuit's;
if per-shot overhead (measurement, reset, repetition delay)
dominates, the job costs near the Gate figure; if gate time
dominates, up to ~20× it.

| Job | Estimate |
|---|---|
| Poisson circuit, 4,096 shots | **0.1 – 1.0 RU** |
| Ground-state preparation, 4,096 shots | **~0.05 RU** (Gate-class, shallow) |
| **Total planned** | **≤ ~1.05 RU** against 9.855143 RU remaining |

Even the pessimistic end leaves ~8.8 RU unspent, and the closed-
unspent ruling stands for everything except these two experiments.
The actual per-job figures replace these estimates in the log the
moment the jobs complete (F-2).

---

*Prepared by Torque, 2026-12-04. Nothing in this package has been
submitted; no RU has been spent. Awaiting David's word to run §3.*
