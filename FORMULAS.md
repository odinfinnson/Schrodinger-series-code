# The Formulas — an elegant series of sets

Every formula this programme teaches or postulates, in one place:
the equation, where it comes from, and the code that runs it.
**Set A is physics** — the published record, credited. **Set B is
ours** — Team Hansen postulations, labelled exploration, each with
the measurement that would prove or break it. Precision rule: the
two sets never borrow each other's authority.

## Set A — the physics (published record)

| # | Formula | Meaning | Origin | Code |
|---|---|---|---|---|
| A1 | iħ ∂ψ/∂t = Ĥψ | The time-dependent Schrödinger equation: how a quantum state evolves | Schrödinger (1926) | `schrodinger.py` (propagate), `quantum_ai_human_multiverse.py` (schrodinger_step) |
| A2 | Ĥ = T̂ + V̂ = −(ħ²/2m)∇² + V(x) | The Hamiltonian: kinetic + potential, part by part | Schrödinger (1926), Part I | `components.py`, `schrodinger.cu` |
| A3 | Ĥψ = Eψ | The eigenvalue problem: only certain energies are allowed | Schrödinger (1926), Part I | `schrodinger.py` (stationary_states), `components.py` (is_stationary) |
| A4 | P(x) = \|ψ(x)\|² | The Born rule: probability is the wave, squared | Born (1926) | `components.py` (born_rule), `schrodinger.py` (probability_density) |
| A5 | ψ = Σ cₙψₙ | Superposition: a general state is a mixture of allowed states | Schrödinger (1926) | `circuits.py`, `hybrid.py` (analogue, Set B) |
| A6 | ∂\|ψ\|²/∂t = 0 | The stationary condition: a state whose probabilities never change | Zwiebach L10.2 | `components.py` (is_stationary) |
| A7 | ψ(boundary) = 0 | Boundary conditions: the walls of the well select the allowed set | Zwiebach L10.2 | grid construction in `schrodinger.py` / `.cu` |
| A8 | S = −Σ pᵢ ln pᵢ · k_B (Boltzmann/Jaynes); S(ρ) = −Tr(ρ ln ρ) (von Neumann) | Entropy: of a distribution, and of a quantum state | Boltzmann; Jaynes (1957); von Neumann (1927) | `quantum_ai_human_multiverse.py` |
| A9 | E_min = k_B T ln 2 per bit erased | Landauer's limit: erasure has a physical price | Landauer (1961) | `quantum_ai_human_multiverse.py` (landauer_min_energy) |
| A10 | Deutsch–Jozsa: one query decides constant vs balanced | A quantum algorithm beating the classical count | Deutsch & Jozsa (1992) | `circuits.py` |

## Set B — the hybrid postulations (Team Hansen — EXPLORATION)

The field = a human, an AI, and the universe of the task, in
interaction: **input → translation → output** (Guidance Principles,
adopted 2026-11-14). The paper: *The Tree in the Sphere: A Field
Theory of Human–AI Hybrid Interaction.*

| # | Postulation | Statement | Code | The measurement that tests it |
|---|---|---|---|---|
| B1 | The Option Field | A working hybrid holds a spread of live options; its uncertainty is the field's Shannon entropy (TP-1) | `hybrid.py` (OptionSpread), `thermo_hybrid.py` | Entropy of real task option-sets, tracked over a build |
| B2 | The Gate | A decision collapses the spread and meters the uncertainty removed; a gate that removes none is theatre | `hybrid.py` (Gate) | Gate logs on real builds: bits removed per decision |
| B3 | Stationary = Done | Work is done when its readings hold steady over time; drifting work is in transit, and we say so | `hybrid.py` (StationaryCheck) | Re-measure finished work tomorrow; count how much moved |
| B4 | Trends Toward Certainty | Repeated gated measurement drives field entropy down; the trend, not the machine, is the property | `certainty.py` | Entropy series across a project, classical or quantum backends alike |
| B5 | Hybrid Work (TP-2) | Gated decisions convert entropy into record — ordered output | `thermo_hybrid.py` | The ledger: work bits vs heat bits per build |
| B6 | Hybrid Heat (TP-3) | Ungated activity adds entropy with no record — churn | `thermo_hybrid.py` | The same ledger, read from the other side |
| B7 | The Cost of Erasure (TP-4) | Removing a bit of uncertainty costs real resource, never zero — the Landauer analogue | `thermo_hybrid.py` (cost_per_bit) | Resource spent per bit removed, across builds |
| B8 | The Boundary | Every system lives inside a boundary; name it honestly and the state can be trusted — the hybrid's psi is defined only inside its named boundary | `boundary.py` (Boundary) | Whether a build's surprises trace to an unnamed boundary |

**The composed model.** B1, B2, B3, B4 and B8 run as ONE system in
`composed.py` (Expansion build S-03): an option field is prepared,
a Boundary is declared for the run, two Gates decide in sequence
across that one shared Boundary under the WS-2 coupling guarantees
(one ledger; sequential crossings; no Boundary mutation mid-run; a
failure leaves the Boundary known, logged, non-advanced; certainty
never inherited between Gates; an abort path so a crashed crossing
never leaves the Boundary locked), and the run's outputs feed the
Stationary Check and a Certainty Trend. Its headline total is the
sum of the successful crossings' METERED removals only — the G-04
honesty rule, applied end to end.

*Sets grow as the lectures do. A Set B row graduates — or is revised
or struck — only by measurement, recorded in `LEARNING-LOG.md`.*
