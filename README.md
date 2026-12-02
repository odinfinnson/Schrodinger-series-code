# Field in Code — the Schrödinger Series, runnable

The lab bench of **The Library of Awesome** (Alpha 2 Omega AI Systems).
The lecture series teaches the physics; this project *proves* it — every
claim in the videos is an assertion you can run.

## The lectures, in code

| Series part | Claim on screen | Where it runs |
|---|---|---|
| Part 2 — Solving It Free | A free wavepacket spreads; nothing holds it | `schrodinger.propagate` with V = 0 |
| Part 3 — What Psi Means | \|ψ\|² is the probability; the books always balance | `schrodinger.probability_density`, `test_books_always_balance` |
| Part 3 — the Gate | A measurement collapses a spread of options — metered, not felt | `hybrid.Gate` (a gate that removes no uncertainty is theatre, and the test says so) |
| Part 4 — Standing Still at Full Energy | Ĥψ = Eψ; only certain energies are allowed | `schrodinger.stationary_states` — a harmonic well returns 0.5, 1.5, 2.5, 3.5 |
| Part 4 — Done | Work is done when its readings hold still | `hybrid.StationaryCheck` |
| The real machine | Superposition and measurement on actual qubits | `circuits.py` — Qiskit; Aer simulator today, IBM Quantum hardware when the key lands |

The theory constructs (`hybrid.py`) are **labelled as theory**, exactly as
they are on screen: an exploration of the human–AI hybrid, built on the
team's field-theory module (`quantum_ai_human_multiverse`, v02 — entropy,
density matrices, and a Schrödinger stepper, 31/31 tests of its own).

## Run it

```bash
python -m unittest test_field_in_code -v   # 6 tests
python schrodinger.py                       # allowed energies + the balancing books
python hybrid.py                            # the gate, metered
python circuits.py                          # superposition ~50/50; Deutsch-Jozsa in one query
```

Needs: numpy, scipy, qiskit, qiskit-aer. For IBM Quantum hardware runs,
set `QISKIT_IBM_TOKEN` (your own key — never commit one).

## The bench

* **IBM Quantum** — simulator now; the account's API key switches
  `circuits.ibm_backend()` to a real quantum computer.
* **NVIDIA developer tools (free tier)** — `schrodinger.cu` is the CUDA
  twin of the Python solver: cuSOLVER for the allowed energies, an RK4
  stepper and cuBLAS bookkeeping for the balancing books. Bench-compile
  on the GPU laptop (RTX 4050) is scheduled with the CUDA toolkit install:
  `nvcc -O2 -o schrodinger schrodinger.cu -lcusolver -lcublas`.
  The physics doesn't change; it just runs at forge speed.

## The series

The Schrödinger Series — five lectures from MIT 8.04 (Zwiebach) applied
to AI energy infrastructure and human–AI team management:
[odinfinnson.com/library](https://odinfinnson.com/library)

*Theorize → prove → build. The shop is also the lab.*

## The corpus

* `FORMULAS.md` — **the elegant series of sets**: Set A, the physics
  (each formula, its origin, its code); Set B, our hybrid postulations
  (each labelled exploration, each with the measurement that tests it).
* `components.py` — the equation part by part (Part 1 as code).
* `quantum_ai_human_multiverse.py` — the team's full theory module,
  contributed whole: field geometry, Schrödinger/Dirac dynamics,
  entropies, the Landauer limit (its own 31-test suite rides with it).
* `thermo_hybrid.py` — the hybrid's analogous thermodynamics (TP-1..4),
  kept as a ledger that must balance.
* `modules.py` — the registry: every module behind one standard plug.

## Ownership

Copyright © 2026 **Alpha 2 Omega AI Systems** (David Hansen). The code is
published for learning — read it, run it, check our work. The hybrid
constructs (the Gate, the Stationary Check, the Option Spread) are the
company's original work, the computational companion to the paper
*The Tree in the Sphere: A Field Theory of Human–AI Hybrid Interaction*.
Terms in `LICENSE`.
