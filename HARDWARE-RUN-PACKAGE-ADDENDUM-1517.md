# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Addendum to HARDWARE-RUN-PACKAGE-2026-12-04.md — the error-1517 fix.

## The failure

The ground-state preparation circuit (`ground_state_preparation.qasm`,
the logical export) was submitted to **ibm_kingston** as one job:

| Field | Value |
|---|---|
| Job | dc9frnkaia7s73epqhsg |
| Backend | ibm_kingston |
| Shots requested | 4,096 |
| Outcome | FAILED in 3 s, during platform-side transpilation |
| Error | 1517 |
| RU charged | **0** |

The platform rejected the circuit before any execution: its own
transpilation of the logical circuit produced an **RZZ gate with angle
2.1135 rad**, outside the Heron r2 supported range **[0, pi/2]**
(summary of the verbatim reason in the browser report). The Poisson
circuit, submitted the same way as a logical circuit, would hit the
same wall — the failure is in the submission form, not in either
circuit.

## The cause

Both files were submitted as *logical* circuits and left for the
platform to transpile. The platform's transpiler, targeting a backend
with fractional-gate support, decomposed a controlled rotation into an
RZZ whose angle it did not then fold back into the supported range —
an out-of-range fractional gate of the platform's own making. A
logical circuit hands the platform the choice of decomposition; this
time it chose an illegal one.

## The fix

Submit **basis-transpiled** circuits: transpile locally with Qiskit
against the target backend's basis set — for Kingston, **cz / rz / sx
/ x** (plus id) — which contains **no rzz instruction at all**. The
failure mode is not patched around; it is absent from the instruction
set. Two new files, built 2026-12-04 (Qiskit 2.6.2, FakeKingston
snapshot, optimisation level 3, transpiler seed **20261204**):

| File | Circuit | Depth | 2-qubit (CZ) | Total ops |
|---|---|---|---|---|
| `poisson_kingston_transpiled.qasm` | Poisson, b = (1, 1, 1, 1), all 8 qubits measured | 5,575 | 2,174 | 10,357 |
| `ground_state_preparation_kingston_transpiled.qasm` | Ground-state preparation, 2 qubits | 12 | 2 | 17 |

(The Poisson figures match the package §2 FakeKingston row exactly —
same backend snapshot, same seed discipline.) The layouts are baked
into the files as physical-qubit QASM, including the measurement
permutation: in the ground-state file, `out[0] = measure $21` and
`out[1] = measure $20`, because the final layout puts logical qubit 0
on physical 21. The package's §4 decode therefore applies to both
files unchanged. No RU was spent building or verifying these files,
and nothing has been submitted yet.

## Verification — basis

For both circuits, in the transpiled circuit object **and** in a
reload of the exported file: the instruction set is a subset of
{cz, id, rz, sx, x} + measure. There is no `rzz` anywhere — the string
does not occur in either file. Reloaded depths reproduce (5,575 / 12)
and the Poisson reload's operation counts match the original exactly.

## Verification — correctness, Poisson

The transpiled circuit was simulated exactly (Aer statevector,
measurements stripped). Its 8 active physical qubits
{0, 1, 2, 3, 4, 5, 16, 23} were compressed to 8 wires, and the logical
frame was recovered through the transpiler's final layout (logical
qubit → compressed wire [6, 3, 7, 2, 4, 1, 5, 0]) — the layout
permutation is accounted for in the decode, not ignored. Against
`poisson_circuit.py`'s verified simulator result for the same circuit:

| Quantity | Transpiled (Kingston) | Module reference | Agreement |
|---|---|---|---|
| P(ancilla = 1) | 0.8230150898 | 0.8230150898 | \|Δ\| ≈ 1.3e-12 |
| Solution slice (anc = 1, phase = 00000) | 0.8214864227 | (slice + leak = P above) | — |
| Phase-register leak (anc = 1, phase ≠ 0) | 0.0015286671 | 0.0015286671 | ~1e-15 |
| Postselected distribution | [0.153579, 0.346421, 0.346421, 0.153579] | same | L1 = 3.0e-15, fidelity 1.0 |

Counts cross-check (Aer, 32,768 shots, seed 20261204, the package's
[anc][phase][sys] decode applied to both): solution-slice fraction
0.81772 (logical) vs 0.82095 (transpiled), both within shot noise
(σ ≈ 0.0021) of the exact 0.82149; distribution L1 between the two
runs 0.0088, the expected sampling scatter at ~27k kept shots. The
transpiler carried the pre-applied measurements through the routing
permutation, so the §4 logging sheet needs no change.

The §2 noise expectation is unchanged: at 2,174 CZ gates the hardware
readout will be a distorted echo, exactly as the package states. This
addendum changes only the submission form, not the physics claim.

## Verification — correctness, ground-state preparation

Transpiled onto physical qubits 20 and 21 (final layout swaps the
pair; handled in the decode as above, and carried in the file's own
measurement lines). Exact statevector of the transpiled circuit, in
the logical frame:

| Quantity | Transpiled | Target |
|---|---|---|
| Probabilities | [0.13336707, 0.36663293, 0.36663293, 0.13336707] | [0.133367, 0.366633, 0.366633, 0.133367] |
| Max abs error vs target | 6.9e-8 (the target is itself 6-dp rounded) | — |
| Fidelity vs the source circuit's state | 1 − 2e-15 | 1 |

## Lesson

**Submit basis-transpiled circuits to IBM primitives; never leave the
decomposition of a logical circuit to the platform.** A logical
circuit can transpile server-side into out-of-range fractional gates
(here: RZZ at 2.1135 rad against a [0, pi/2] range) and be rejected
before execution. A locally transpiled circuit in the backend's basis
set (cz/rz/sx/x) cannot contain the offending instruction at all.
Also logged in LEARNING-LOG.md, 2026-12-04.

## Run 2 result — the preparation circuit on hardware (2026-12-04)

The corrected file was submitted the same day, through the platform
route:

| Field | Value |
|---|---|
| File | `ground_state_preparation_kingston_transpiled.qasm` |
| Job | dc9g0rg6hquc73a5vj00 |
| Backend | ibm_kingston |
| Shots | 4,096 |
| Submitted | 2026-12-04T18:03:27Z |
| Completed | 2026-12-04T18:03:34Z (7 s wall; 3 s on the QPU) |
| Usage | **0.04621 RU** (per-job figure recorded — audit fix F-2 satisfied) |

Full counts, every bitstring (audit fix F-1 satisfied), in the
file's own measured-bit order — the measurement lines carry the
layout permutation, so the decode reads as-is:

    {"00": 653, "01": 1443, "10": 1468, "11": 532}   (4,096 total)

Scored against the transpiled circuit's verified statevector
probabilities (verification section above):

| State | Count | Readback | Prepared | Deviation |
|---|---|---|---|---|
| 00 | 653 | 0.15942383 | 0.13336707 | +0.02605676 |
| 01 | 1,443 | 0.35229492 | 0.36663293 | −0.01433801 |
| 10 | 1,468 | 0.35839844 | 0.36663293 | −0.00823449 |
| 11 | 532 | 0.12988281 | 0.13336707 | −0.00348426 |

**Verdict: AGREE**, under the adopted hardware-noise criterion
(2026-12-03: each state's readback within 0.05 of prepared, AND
option-state fidelity ≥ 95%). Per-state arm: max |deviation| =
0.02605676 — inside 0.05 on all four states. Fidelity arm: all four
bitstrings are prepared states of this circuit, so every shot
landed on an option state — 4,096/4,096 = 100%; the distribution
fidelity (Σ√(p·q))² = 0.998626 (99.86%) clears 95% under that
reading too. Total variation distance 0.026057. The one visible
noise signature: only state 00 gained weight (+0.026, roughly 5σ of
shot noise at this shot count) while the other three all lost —
consistent with relaxation toward |00⟩ across the circuit and
readout. Named, not corrected away.

**Balance of record.** The trial balance read **9.826809 RU** at
12:01 CST (18:01Z) — down 0.028334 from the 9.855143 read earlier
in the session. The drop sits around the FAILED logical job
dc9frnkaia7s73epqhsg, whose usage line still reads "Not yet
finalized": the 0.028334 is recorded as **PROVISIONAL,
unattributed-final** — it may settle differently when IBM finalises
that job, and it is not booked as a spend. (This refines the
"RU charged 0" line in the failure table above: that was the figure
shown at failure time, before the job's usage began to move.) Run 2
above used 0.04621 RU. Expected remaining: 9.826809 − 0.04621 =
**≈ 9.7806 RU** — not re-read since the run, so an expectation, not
a measurement.
"""

## Run 1 status — PARKED for the laptop sitting (2026-12-04)

Run 1 — the corrected Poisson circuit,
`poisson_kingston_transpiled.qasm` on **ibm_kingston**, 4096 shots —
was **NOT SUBMITTED** on Dec 4 and is **PARKED for the next computer
sitting**, where David's laptop Chrome (a desktop browser with real
headroom) is the venue. The IBM trial window runs to **~Dec 8,
2026**, so the sitting should land before then if possible.

**Why it did not submit — the evidence pattern.** The circuit is
heavy: 10,357 operations, depth 5,575, 2,174 CZ gates, a 124 KB
QASM file. With it loaded, the IBM Composer page saturates:

- The run dialog's QPU (backend) list **failed to load on every
  attempt with this circuit open (0/4)** — across the device (phone)
  browser and the desktop-class cloud browser — while the same list
  **loaded 3/3 with light circuits**, including Run 2's successful
  submission the same day. The fetch starves under the heavy page;
  it is not an account, instance, or backend problem (ibm_kingston
  showed Online, 0 pending jobs).
- Automated clicks time out entirely with the heavy circuit loaded,
  in both browsers — the dialog could not even be opened by
  automation.
- Lightening routes failed for the same reason: switching views or
  collapsing the panels requires clicks, and those clicks themselves
  time out on the saturated page. The browser session cannot issue
  authenticated API POSTs, so the platform-API route is closed from
  these sessions.
- David tried from his side as well (the OpenQASM view, the page's
  other dropdown, and repeated dialog attempts); his clicks open the
  dialog, but the QPU list still starved. His verdict on the route:
  "The browser is incredibly slow." He chose one more try, then
  accepted the park.

**State of record.** **No RU was spent on Run 1** — the trial
balance is unchanged at **9.780599 RU**. The circuit was not
altered; it remains loaded and verified in the cloud Composer tab,
and the file of record is the statevector-verified
`poisson_kingston_transpiled.qasm` in this folder. The browser task
was stood down. What failed is the **submission route**, not the
circuit (statevector-verified, § above) and not the science: the
Poisson hardware readout — the measured decoherence echo this run
exists to capture — is still owed, and lands when the laptop
sitting submits it. Also logged in LEARNING-LOG.md, 2026-12-04, and
carried on the computer-sitting checklist
(`computer-sitting-CHECKLIST_v01.md`, Job 3).
