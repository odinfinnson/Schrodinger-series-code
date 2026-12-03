# EXPANSION AUDIT — Field in Code HAVE / NEED matrix

*Read-only audit, 2026-12-03 (Torque). Scope: `field-in-code/` (all
modules + tests + FORMULAS.md + README + ROADMAP + BUILD-ORDER_v01),
`EXPANSION-PROGRAMME_v01.md`, and the kit theory folder
(`QUANTUM-AI-HUMAN-MULTIVERSE_v02-DRAFT.md` headings + the v02 theory
module it ships). Test claims were verified by running the suites —
see §2. Status key: **HAVE** = code exists and is covered by a passing
test or a logged bench run · **PARTIAL** = code exists but untested,
analogue-only, or one bench only · **MISSING** = named in theory, no
code.*

*Precision rule holds throughout: Set A is published physics; Set B
is Team Hansen postulation, labelled exploration. The matrix reports
code status, never truth status.*

© 2026 Alpha 2 Omega AI Systems. All rights reserved.

---

## 1. Inventory — theory elements × three benches

### Set A — the physics (FORMULAS.md A1–A10)

| # | Element | Classical (Python) | GPU / CUDA | Quantum (Qiskit) | Still needed for a full three-bench implementation |
|---|---|---|---|---|---|
| A1 | Time-dependent Schrödinger eq. iħ ∂ψ/∂t = Ĥψ | **HAVE** — `schrodinger.py: propagate()` via theory module `schrodinger_step()`; tested (books-balance test) | **PARTIAL** — `schrodinger.cu` RK4 stepper on-device; source complete, **never compiled** (laptop MSVC blocker) | n/a (dynamics, not a circuit) | Compile + run the .cu; add a CUDA-vs-Python agreement test |
| A2 | Hamiltonian Ĥ = T̂ + V̂ | **HAVE** — `schrodinger.py: hamiltonian()`; `components.py` splits T̂/V̂ actions; reassembly test passes (<1e-8) | **PARTIAL** — in `schrodinger.cu` (host-assembled H + `apply_hamiltonian` kernel); uncompiled | n/a | Same compile gate; a components-style T̂/V̂ split on GPU does not exist |
| A3 | Eigenvalue problem Ĥψ = Eψ | **HAVE** — `schrodinger.py: stationary_states()`; test: harmonic well 0.5/1.5/2.5/3.499 vs expected 0.5/1.5/2.5/3.5 | **PARTIAL** — cuSOLVER `Dsyevd` eigensolve in `schrodinger.cu`; uncompiled | n/a | Compile gate; no quantum eigensolver (VQE/QPE) exists or is claimed |
| A4 | Born rule P(x) = \|ψ(x)\|² | **HAVE** — `components.py: born_rule()`, `schrodinger.py: probability_density()`; conservation tested over propagation | **PARTIAL** — cuBLAS `Dznrm2` norm check in `schrodinger.cu` (total probability only, not the density array); uncompiled | **HAVE (by measurement)** — every circuit run is a Born-rule sampling; counts logged | GPU density-array output; nothing else material |
| A5 | Superposition ψ = Σ cₙψₙ | **HAVE** — theory module statevector machinery; hybrid analogue in `hybrid.py` (Set B side) | **MISSING** | **HAVE** — `circuits.py: superposition_and_measure()` on Aer; **IBM hardware 2026-12-03, ibm_marrakesh** {0: 397, 1: 627}, AGREE (LEARNING-LOG) | A GPU statevector simulator is not needed for the programme; skip unless Part 5 composition wants one |
| A6 | Stationary condition ∂\|ψ\|²/∂t = 0 | **HAVE** — `components.py: is_stationary()` (least-squares E fit + residual); tested against eigensolver output | **MISSING** (eigenvectors exist in the .cu path only as NOVECTOR mode — no state readback, no stationarity check) | n/a | If the .cu ever returns vectors, add the check; low priority |
| A7 | Boundary conditions ψ(boundary) = 0 | **HAVE** — implicit in grid construction (`schrodinger.py`, Dirichlet finite differences) | **HAVE (in source)** — same construction in `schrodinger.cu`; uncompiled | n/a | Compile gate only |
| A8 | Entropy — Boltzmann/Jaynes S = −Σ pᵢ ln pᵢ · k_B; von Neumann S(ρ) = −Tr(ρ ln ρ) | **HAVE** — theory module: `shannon_entropy`, `jaynes_entropy_si`, `boltzmann_entropy`, `von_neumann_entropy`, plus Rényi + cross-entropy; TestEntropySuite passes | **MISSING** | **MISSING** (no entropy computed from circuit output anywhere) | A circuit-counts → entropy bridge is the natural quantum-side gap (feeds B4); no GPU need identified |
| A9 | Landauer limit E_min = k_B T ln 2 / bit | **HAVE** — theory module `landauer_min_energy()`; tested | n/a | n/a | None — a constant, not a computation. Its hybrid analogue is B7/TP-4 |
| A10 | Deutsch–Jozsa (one query, constant vs balanced) | **HAVE** — theory module `deutsch_jozsa()` (statevector); tested | **MISSING** | **HAVE** — `circuits.py: deutsch_jozsa()` on Aer ({'11': 256}); **IBM hardware 2026-12-03, ibm_kingston** {11: 955, 01: 43, 10: 24, 00: 2}, AGREE; first attempt on ibm_fez DISAGREE → lesson logged (verify the submitted circuit) | Hardware runs were made via the IBM Platform Composer/OpenQASM, **not** via `circuits.py: ibm_backend()` — the API-token route is walled (LEARNING-LOG, 2026-12-03). Code-side hardware path remains unproven |

### Set B — the hybrid postulations (FORMULAS.md B1–B8; TP-1..TP-4 live in B1/B5/B6/B7)

| # | Element | Classical (Python) | GPU / CUDA | Quantum (Qiskit) | Still needed |
|---|---|---|---|---|---|
| B1 | **The Option Field** (TP-1: field uncertainty = Shannon entropy of live options) | **HAVE** — `hybrid.py: OptionSpread` (normalises to 1, `uncertainty()` = Shannon entropy); `thermo_hybrid.py: field_entropy()`; tested | **MISSING** | **MISSING** — no amplitude/probability encoding of an option field as a circuit | The signature gap: no GPU or quantum form of the hybrid's central object |
| B2 | **The Gate** (decision collapses the spread, meters bits removed; zero-removal = theatre) | **HAVE** — `hybrid.py: Gate.decide()` returns before/after/removed + `theatre` flag; tested both ways (metered 1.485475 bits logged 2026-12-02; single-option gate flags theatre) | **MISSING** | **PARTIAL (analogue only)** — measurement in `circuits.py` is the physics the Gate mirrors, but no circuit *is* a Gate: no option-field state preparation, no metered-removal readout | A Qiskit Gate: prepare an option distribution, measure, report bits removed in the same dict shape as `hybrid.Gate` |
| B3 | **Stationary Check** (Stationary = Done: readings hold steady, else in transit) | **HAVE** — `hybrid.py: StationaryCheck.is_done()`; `components.py: is_stationary()` is its physics twin; tested both | **MISSING** | **MISSING** | Nothing structural — the check is backend-agnostic; it has simply never been fed GPU or quantum readings |
| B4 | **Trends Toward Certainty** (repeated gated measurement drives entropy down) | **HAVE** — `certainty.py: CertaintyTrend` (slope, converging, settled, measurements-to-target with honest None); tested incl. the flat-system case | **MISSING (interface only)** — `modules.py` registers certainty for `parallel-cuda`, but no CUDA code produces readings for it | **MISSING (interface only)** — registered for `quantum-sim`/`quantum-hardware` in `modules.py`; nothing feeds it circuit output | The registry promises four backends; one exists. Feed it Aer/hardware counts→entropy (A8 bridge) and the claim becomes real |
| B5 | **Hybrid Work** (TP-2: gated decisions convert entropy into record) | **HAVE** — `thermo_hybrid.py: HybridThermo.gate()` + `work_total` ledger; balance test passes | **MISSING** | **MISSING** | Rides on B1/B2's missing benches |
| B6 | **Hybrid Heat** (TP-3: ungated activity adds entropy, no record — churn) | **HAVE** — `thermo_hybrid.py: churn()` + `heat_total`, `efficiency()`; tested | **MISSING** | **MISSING** | Same as B5 |
| B7 | **The Cost of Erasure** (TP-4: removing a bit of uncertainty costs real resource, never zero) | **HAVE** — `thermo_hybrid.py: cost_per_bit()`; `gate()` raises on zero cost (TP-4 enforced in code); tested | **MISSING** | **MISSING** | A real-resource ledger fed by actual builds (the FORMULAS "measurement that tests it") is process, not code — no build has logged real cost/bit yet |
| B8 | **The Boundary** (every system lives inside a named boundary; the hybrid's psi is defined only inside it) | **PARTIAL** — present as doctrine (FORMULAS, Series Part 4 T17b → Part 5) and as geometry in the theory module (see below); **no Boundary object, no boundary check, in `hybrid.py`** | **MISSING** | **MISSING** | The only Set B row with no dedicated classical code. Needs: a Boundary construct (named scope, what's inside/outside) the Gate and Stationary Check can consult |

### Constructs inside the theory module (`quantum_ai_human_multiverse.py`, 1,326 lines) not listed in FORMULAS.md

These are real, tested classical code that the FORMULAS sets never mention — the corpus is bigger than its own index.

| Construct | Status |
|---|---|
| Dirac Hamiltonian / Dirac dynamics layer (v02 §3.5) | **HAVE classical** — `dirac_hamiltonian()`; TestDiracAndRelativity passes. No CUDA, no circuit form. Not in FORMULAS Set A (the lineage names Dirac; no A-row) |
| Entropy suite extras: Rényi entropy, cross-entropy, density matrices, partial trace, Rényi mutual information | **HAVE classical**, tested. No other bench |
| Stabilizer Rényi entropy M2 ("magic", v02 §3.8) | **HAVE classical** — `stabilizer_renyi_m2()`; tested. No other bench |
| Decoherence / dephasing channel `dephase(rho, lam)` | **HAVE classical**, TestDecoherence passes. No Qiskit noise-model counterpart |
| Markov chains + stationary distribution (v02 §3.7) | **HAVE classical**, tested (seed-42 measured values in v02 §5.1) |
| Quantum algorithms, statevector form: Grover search, QFT, Shor (small N), teleportation | **HAVE classical simulation**, TestAlgorithms passes. **No Qiskit versions** — `circuits.py` holds only superposition + DJ. None has run on hardware |
| Tree in the Sphere geometry: `YggdrasilTree`, `RiemannianSphere`, `EinsteinRosenBridge`, `MobiusStrip`, `FieldGrid`, `Node` | **HAVE classical**, TestGeometryAndTree passes. This is the paper's title construct as code; FORMULAS.md never lists it |
| The hybrid loop itself: `QuantumAIhumanMultiverse` class — energy input → `step()`/`run_simulation(ai_transform)` → energy output, nodes evolving by Schrödinger/Markov/decay | **HAVE classical**, tested. This is the closest existing code to the **translation step** (see §4) |
| Particle layer (quark charges/masses, PDG values; v02 §3.9, toy rules labelled) | **HAVE classical** (data + Node rules), tested |
| Relativity-adjacent: `lorentz_gamma`, `running_coupling` | **HAVE classical**, tested. Einstein's field equations themselves (v02 §3.2): **no tensor code** — geometry layer only |
| Futhark layer (v02 §2.5) + I Ching state layer (v02 §2.6) | **HAVE classical** — `elder_futhark_ai()`, hexagram/changing-lines functions; TestFuthark passes. Labelled layers of the construct; no other bench, none claimed |

### Programme-level items (ROADMAP / BUILD-ORDER)

| Item | Status |
|---|---|
| Part 5 composed model (superposition + gate + stationary + boundary working together; ROADMAP lane 1) | **MISSING** — the parts exist separately (except Boundary); no composed module |
| WS-2 multidynamic coupling (two option fields, coupled gates; Grok) | **MISSING** — no coupled-systems module exists |
| WS-1 correspondence checks (hybrid bookkeeping reduces to physics bookkeeping with the human term removed; GrokBot) | **PARTIAL** — the ledger-balance and books-balance tests are correspondence-adjacent, but no dedicated adversarial correspondence suite has landed |
| WS-3 Lab Pack notebooks (ChatGPT) | **MISSING** — no notebooks in the repo |
| WS-4 citation data module (Gemini) | **MISSING** — citations live as prose in FORMULAS.md / lecture panels, not as structured data in code |
| WS-5 derivation review (Claude) | **IN FLIGHT** — TASK-002 in the Torque↔Claude handoff doc (issue list on `thermo_hybrid.py` + FORMULAS Set B) |
| WS-6 reader's eye (Copilot) | Not landed — and this audit already found one stumble it would catch: README says the field-in-code suite is "6 tests"; it is 11 (see §2) |
| Module registry (`modules.py`) | **HAVE** — 8 modules registered behind one plug; tested. Note: the registry advertises backends (certainty × 4, circuits × 2) that the code behind them does not yet fill — see B4 |

---

## 2. Verified test results (run 2026-12-03, this audit)

Environment: `~/workspace/quantum/venv` (Qiskit 2.6.2 + qiskit-aer), `python -m unittest`, run from the `field-in-code/` directory.

| Suite | Claim on record | Verified result |
|---|---|---|
| `test_field_in_code.py` | README: "6 tests" | **11/11 PASS** (18.6 s) — the suite outgrew the README: Born rule ×2, Gate ×2, Stationary ×2, Expansion (registry, trend, flat-system honesty) ×3, Corpus (components reassembly, thermo ledger) ×2. README count is stale |
| `test_quantum_ai_human_multiverse.py` | 31/31 (README, module docs) | **31/31 PASS** (0.4 s) — claim exact |
| `circuits.py` self-run (Aer simulator) | superposition ~50/50; DJ {'11': 256} | **Reproduced**: superposition {'0': 525, '1': 499}; DJ balanced {'11': 256}; `ibm_backend()` correctly returns "not yet" with no token |
| IBM Quantum hardware | 2 runs, 2026-12-03 (LEARNING-LOG) | **Logged, not re-run by this audit**: superposition on ibm_marrakesh {0: 397, 1: 627} AGREE; DJ on ibm_kingston {11: 955, …} AGREE; ibm_fez attempt DISAGREE with lesson. Total cost 0.098465 of 10 RUs. Trial window closes ~2026-12-08 |
| `schrodinger.cu` | "written 2026-12-02; bench-compile pending" | **Source complete**: 168 lines, self-contained — cuSOLVER Hermitian eigensolve (Part 4 claim) + RK4 propagation with cuBLAS norm check (Part 3 claim), full error-check macros, prints both expected results. **Never compiled or run.** Sole blocker is the laptop's missing MSVC host compiler (`cl.exe`); CUDA toolkit 13.4 is installed and `nvcc` works (verified at the Dec 3 laptop sitting). The file header's "toolkit install is a scheduled item" comment is stale — the toolkit is in; only Build Tools are owed. One command once they are: `nvcc -O2 -o schrodinger schrodinger.cu -lcusolver -lcublas` |

---

## 3. Gap list — ranked by size of win

Signature constructs first, per the programme's rule: the hybrid's own
constructs outrank physics coverage, because Set A already has three
benches of literature behind it and Set B has only us.

1. **The quantum Gate (B2).** The hybrid's signature construct has no
   circuit form. Classically the Gate is complete and tested — a spread
   goes in, bits removed come out, theatre is flagged. On the quantum
   bench there is only the analogue: measurement in `circuits.py`
   mirrors what the Gate does, but no circuit *is* a Gate. Nothing
   prepares an option field as a circuit state, and nothing reads a
   measurement back as metered removal in the `hybrid.Gate` dict shape.
   This is the biggest single win on the list: the construct the whole
   model is named for, running on the bench the programme exists to
   prove.
2. **The Boundary object (B8).** The only Set B row with no dedicated
   code at all. The Boundary exists as doctrine in FORMULAS and as
   geometry in the theory module's Tree in the Sphere classes, but
   `hybrid.py` has no Boundary construct — no named scope declaring
   what is inside and what is outside that the Gate and the Stationary
   Check could consult. Until it exists as code, every hybrid reading
   is taken on trust about where the system ends.
3. **CertaintyTrend's missing backends (B4).** `modules.py` registers
   CertaintyTrend for four backends; only the classical one produces
   readings. The missing piece is small and specific: a bridge that
   turns circuit counts — Aer first, hardware when budget allows —
   into an entropy series the trend can consume (the A8 gap: no entropy
   is computed from circuit output anywhere). Build the bridge and the
   registry's promise becomes honest, B3 gets its first quantum
   readings for free, and B4 stops being an interface with one
   implementation.
4. **The CUDA compile (A1–A3, A7).** `schrodinger.cu` is finished
   code: 168 lines carrying both lecture claims (cuSOLVER eigensolve,
   RK4 propagation with a cuBLAS norm check), never compiled. The sole
   blocker is the laptop's missing MSVC host compiler — CUDA toolkit
   13.4 is installed and `nvcc` verified working at the Dec 3 sitting;
   the header comment saying the toolkit install is pending is stale.
   One Build Tools install and one command unblock the entire GPU
   bench and close four PARTIAL rows at once — the cheapest large win
   on this list, gated on a laptop sitting rather than on any writing.
5. **The Part 5 composed model and WS-2 coupled systems.** Both are
   MISSING, and the composition is blocked on gap 2: superposition,
   Gate, and Stationary Check exist as separate tested parts, but
   nothing runs them together inside a named Boundary, which is what
   the Part 5 lecture claims the hybrid *is*. WS-2 (two option fields,
   coupled gates) has no module at all and builds naturally on the
   composed model once it stands.
6. **The smaller gaps.** Qiskit versions of the algorithms the theory
   module already simulates classically — Grover, QFT, Shor (small N),
   teleportation — so the circuit bench holds more than superposition
   and Deutsch–Jozsa. WS-1's dedicated adversarial correspondence suite
   (the existing ledger tests are adjacent, not the suite itself).
   WS-3's Lab Pack notebooks and WS-4's citation data module, both
   absent outright. And TP-4's open measurement: `cost_per_bit()` is
   enforced in code, but no actual build has ever logged a real
   cost-per-bit — the measurement FORMULAS names as the one that tests
   TP-4 is still process waiting to happen, not a result on record.

---

## 4. Named but not yet formulated

These are named in the theory and have no formulation — no operator,
no code object, no test. Listing them here is not a defect report on
the code; it is the honest edge of the theory, and the precision rule
applies to them in full: they are carried as named, never filled in
by implication.

- **The translation step.** The doctrine says classical-computing
  processes are translated into hybrid-model processes; no operator
  states how, and no code object performs it. The nearest implicit
  form is the theory module's `QuantumAIhumanMultiverse` class — an
  input → `step()`/`run_simulation(ai_transform)` → output loop — but
  an analogy inside a simulation is not a definition of the step.
- **The Brain Tennis test.** The Deutsch-vs-Lloyd seam (decoherence
  against best explanation, from the 1997 exchange David recovered)
  is adopted as the model's evaluation criterion, but no pass/fail
  rule exists: nothing states what a system must show to pass, or
  what observation would fail it. Until a rule is written it is a
  standard the programme points at, not a test it runs.
- **"Quantum pushups" / "cosmic Q".** David's terms, carried verbatim
  and deliberately undefined. They are his to define; no seat fills
  them in for him, and no code waits on a guess at their meaning.
- **Einstein's field equations and Maxwell's equations.** Lineage
  layers with no code behind them: the theory module has relativity-
  adjacent helpers (`lorentz_gamma`, `running_coupling`) and geometry,
  but no tensor-level field equations and no Maxwell solver. That is
  honest as long as they stay labelled framing — which the Expansion
  Programme's standing precision note already does: the lineage is
  David's framing, attributed as such, and no bench claims these
  layers as implemented.